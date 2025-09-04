"""
Database-enabled Instagram Scraper
Enhanced version that stores data directly to the database
"""

import logging
import time
from datetime import datetime, timedelta
from apify_client import ApifyClient
from typing import List, Dict, Optional
import config

# Import database models
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db_manager, Creator, Post

class DatabaseInstagramScraper:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.client = ApifyClient(config.APIFY_TOKEN)
        self.actor_id = config.APIFY_INSTAGRAM_ACTOR_ID
        
    def add_creator_to_database(self, username: str, niche: str = None) -> int:
        """Add a new creator to the database or return existing one's ID"""
        session = db_manager.get_session()
        try:
            # Check if creator already exists
            creator = session.query(Creator).filter_by(username=username).first()
            
            if not creator:
                creator = Creator(
                    username=username,
                    niche=niche or 'unknown',
                    collection_status='active'
                )
                session.add(creator)
                session.commit()
                self.logger.info(f"➕ Added new creator @{username} to database")
            else:
                self.logger.info(f"👤 Found existing creator @{username}")
            
            creator_id = creator.id
            return creator_id
            
        except Exception as e:
            session.rollback()
            self.logger.error(f"❌ Error adding creator: {str(e)}")
            return None
        finally:
            session.close()
    
    def scrape_and_store_posts(self, username: str, max_posts: int = 10, niche: str = None) -> int:
        """
        Scrape posts from Instagram and store directly to database
        Returns number of new posts added
        """
        self.logger.info(f"🔍 Scraping and storing posts from @{username}")
        
        # Add creator to database and get the ID
        creator_id = self.add_creator_to_database(username, niche)
        if not creator_id:
            return 0
        
        try:
            # Use the proven working scraping method
            run_input = {
                "directUrls": [f"https://www.instagram.com/{username}/"],
                "resultsLimit": max_posts,
                "resultsType": "posts", 
                "addParentData": False,
                "onlyPostsNewerThan": (datetime.now() - timedelta(days=60)).isoformat(),
                "includeContent": True
            }
            
            # Start the actor run
            self.logger.info(f"📡 Starting Apify actor run for @{username}")
            run = self.client.actor(self.actor_id).call(run_input=run_input)
            
            # Fetch results
            items = list(self.client.dataset(run["defaultDatasetId"]).iterate_items())
            self.logger.info(f"📊 Retrieved {len(items)} items from @{username}")
            
            # Store posts in database
            session = db_manager.get_session()
            new_posts_count = 0
            
            try:
                for item in items:
                    # Skip error items
                    if 'error' in item:
                        self.logger.warning(f"⚠️ Skipped error item: {item.get('errorDescription', 'Unknown error')}")
                        continue
                    
                    # Extract post ID
                    post_id = str(item.get('id') or item.get('shortCode') or '')
                    if not post_id:
                        continue
                    
                    # Check if post already exists
                    existing_post = session.query(Post).filter_by(post_id=post_id).first()
                    if existing_post:
                        self.logger.debug(f"📄 Post {post_id} already exists, skipping")
                        continue
                    
                    # Create new post record
                    post_data = self._extract_post_data(item, creator_id, username)
                    post = Post(**post_data)
                    
                    session.add(post)
                    new_posts_count += 1
                    self.logger.debug(f"➕ Added post {post_id}")
                
                # Update creator's last scraped timestamp
                session.query(Creator).filter_by(id=creator_id).update({
                    'last_scraped': datetime.now(),
                    'collection_status': 'completed'
                })
                
                session.commit()
                self.logger.info(f"✅ Stored {new_posts_count} new posts from @{username}")
                
                return new_posts_count
                
            except Exception as e:
                session.rollback()
                self.logger.error(f"❌ Error storing posts: {str(e)}")
                return 0
            finally:
                session.close()
                
        except Exception as e:
            self.logger.error(f"❌ Failed to scrape @{username}: {str(e)}")
            return 0
    
    def _extract_post_data(self, item: dict, creator_id: int, username: str) -> dict:
        """Extract post data from Apify result item"""
        
        # Calculate engagement metrics
        likes = item.get('likesCount', 0)
        comments = item.get('commentsCount', 0)
        views = item.get('videoViewCount') or item.get('videoPlayCount', 0)
        
        engagement_rate = self._calculate_engagement_rate(likes, comments, views)
        
        # Determine if viral
        is_viral = engagement_rate > 0.15  # 15% engagement threshold
        viral_score = min(engagement_rate * 2, 1.0)  # Scale to 0-1
        
        # Extract post data
        post_data = {
            'creator_id': creator_id,
            'post_id': str(item.get('id') or item.get('shortCode') or ''),
            'url': item.get('url', ''),
            'post_type': item.get('type', 'Unknown'),
            'caption': item.get('caption', ''),
            'hashtags': ', '.join(item.get('hashtags', [])),
            'likes': likes,
            'comments': comments,
            'views': views,
            'engagement_rate': engagement_rate,
            'viral_score': viral_score,
            'is_viral': is_viral,
            'video_url': item.get('videoUrl', ''),
            'transcript': item.get('caption', ''),  # Use caption as transcript
            'scraped_at': datetime.now()
        }
        
        # Parse timestamp if available
        if 'timestamp' in item and item['timestamp']:
            try:
                post_data['timestamp'] = datetime.fromisoformat(item['timestamp'].replace('Z', '+00:00'))
            except:
                pass
        
        return post_data
    
    def _calculate_engagement_rate(self, likes: int, comments: int, views: int) -> float:
        """Calculate engagement rate for a post"""
        if views == 0:
            return 0.0
        return (likes + comments) / views if views > 0 else 0.0
    
    def bulk_scrape_creators(self, creators: List[Dict[str, str]], max_posts_per_creator: int = 10) -> Dict[str, int]:
        """
        Scrape multiple creators and store all data to database
        creators: List of dicts with 'username' and optionally 'niche'
        Returns dict mapping username to number of posts added
        """
        self.logger.info(f"🎯 Starting bulk scrape of {len(creators)} creators")
        
        results = {}
        
        for i, creator_info in enumerate(creators, 1):
            username = creator_info['username']
            niche = creator_info.get('niche', 'unknown')
            
            self.logger.info(f"[{i}/{len(creators)}] Processing @{username}")
            
            try:
                posts_added = self.scrape_and_store_posts(username, max_posts_per_creator, niche)
                results[username] = posts_added
                
                # Rate limiting - be nice to APIs
                time.sleep(3)
                
            except Exception as e:
                self.logger.error(f"❌ Failed to process @{username}: {str(e)}")
                results[username] = 0
        
        # Summary
        total_posts = sum(results.values())
        successful_creators = len([r for r in results.values() if r > 0])
        
        self.logger.info(f"🎉 Bulk scrape complete:")
        self.logger.info(f"   📊 {total_posts} total posts added")
        self.logger.info(f"   ✅ {successful_creators}/{len(creators)} creators processed successfully")
        
        return results
    
    def get_database_stats(self) -> Dict[str, int]:
        """Get current database statistics"""
        session = db_manager.get_session()
        try:
            stats = {
                'total_creators': session.query(Creator).count(),
                'total_posts': session.query(Post).count(),
                'viral_posts': session.query(Post).filter_by(is_viral=True).count(),
                'validated_posts': session.query(Post).filter_by(is_validated=True).count()
            }
            
            # Average engagement rate
            from sqlalchemy import func
            avg_engagement = session.query(Post).with_entities(
                func.avg(Post.engagement_rate)
            ).scalar()
            stats['avg_engagement_rate'] = float(avg_engagement or 0.0)
            
            return stats
        finally:
            session.close()
    
    def validate_post_quality(self, post_id: str, is_good_quality: bool, notes: str = None) -> bool:
        """Mark a post as validated with quality assessment"""
        session = db_manager.get_session()
        try:
            post = session.query(Post).filter_by(post_id=post_id).first()
            if post:
                post.is_validated = True
                post.exclude_from_analysis = not is_good_quality
                if notes:
                    post.notes = notes
                session.commit()
                self.logger.info(f"✅ Validated post {post_id}: quality={'good' if is_good_quality else 'poor'}")
                return True
            else:
                self.logger.warning(f"⚠️ Post {post_id} not found for validation")
                return False
        except Exception as e:
            session.rollback()
            self.logger.error(f"❌ Error validating post: {str(e)}")
            return False
        finally:
            session.close()