"""
Agent 1: Instagram Scraper
Collects viral post data from Instagram using Apify
"""

import logging
import pandas as pd
import time
from datetime import datetime, timedelta
from apify_client import ApifyClient
from typing import List, Dict, Optional
import config

class InstagramScraper:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.client = ApifyClient(config.APIFY_TOKEN)
        self.actor_id = config.APIFY_INSTAGRAM_ACTOR_ID
        
    def scrape_account_posts(self, username: str, max_posts: int = 5) -> List[Dict]:
        """
        Scrape posts from a specific Instagram account using PROVEN working method
        """
        self.logger.info(f"🔍 Scraping posts from @{username} (using working method)")
        
        try:
            # Use the PROVEN working approach from successful scraper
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
            
            # Fetch results using proven data mapping
            posts = []
            items = list(self.client.dataset(run["defaultDatasetId"]).iterate_items())
            
            self.logger.info(f"📊 Retrieved {len(items)} items from @{username}")
            
            # Process items with better error handling
            for item in items:
                # Skip error items
                if 'error' in item:
                    self.logger.warning(f"⚠️ Skipped error item: {item.get('errorDescription', 'Unknown error')}")
                    continue
                
                # Extract data using proven field mapping
                post_data = {
                    'username': username,
                    'post_id': str(item.get('id') or item.get('shortCode') or ''),
                    'url': item.get('url', ''),
                    'caption': item.get('caption', ''),
                    'likes': item.get('likesCount', 0),
                    'comments': item.get('commentsCount', 0),
                    'views': item.get('videoViewCount') or item.get('videoPlayCount', 0),
                    'video_url': item.get('videoUrl', ''),
                    'timestamp': item.get('timestamp', ''),
                    'hashtags': ', '.join(item.get('hashtags', [])),
                    'post_type': item.get('type', 'Unknown'),
                    'engagement_rate': self._calculate_engagement_rate(
                        item.get('likesCount', 0),
                        item.get('commentsCount', 0),
                        item.get('videoViewCount') or item.get('videoPlayCount', 0)
                    ),
                    'scraped_at': datetime.now().isoformat()
                }
                posts.append(post_data)
            
            self.logger.info(f"✅ Scraped {len(posts)} video posts from @{username}")
            return posts
            
        except Exception as e:
            self.logger.error(f"❌ Failed to scrape @{username}: {str(e)}")
            return []
    
    def _calculate_engagement_rate(self, likes: int, comments: int, views: int) -> float:
        """Calculate engagement rate for a post"""
        if views == 0:
            return 0.0
        return (likes + comments) / views if views > 0 else 0.0
    
    def scrape_multiple_accounts(self, accounts: List[str]) -> pd.DataFrame:
        """
        Scrape posts from multiple accounts and return as DataFrame
        """
        self.logger.info(f"🎯 Scraping {len(accounts)} accounts: {', '.join(accounts)}")
        
        all_posts = []
        
        for account in accounts:
            posts = self.scrape_account_posts(account, config.MAX_POSTS_PER_ACCOUNT)
            all_posts.extend(posts)
            
            # Rate limiting - be nice to APIs
            time.sleep(2)
        
        if not all_posts:
            self.logger.warning("⚠️ No posts scraped from any account")
            return pd.DataFrame()
        
        # Convert to DataFrame
        df = pd.DataFrame(all_posts)
        
        # Filter by engagement rate
        if config.MIN_ENGAGEMENT_RATE > 0:
            initial_count = len(df)
            df = df[df['engagement_rate'] >= config.MIN_ENGAGEMENT_RATE]
            filtered_count = len(df)
            self.logger.info(f"📊 Filtered posts: {initial_count} → {filtered_count} (min engagement: {config.MIN_ENGAGEMENT_RATE})")
        
        # Sort by engagement rate descending
        df = df.sort_values('engagement_rate', ascending=False)
        
        self.logger.info(f"✅ Successfully scraped {len(df)} viral posts")
        return df
    
    def save_data(self, df: pd.DataFrame, filename: str) -> bool:
        """Save scraped data to CSV file"""
        try:
            df.to_csv(filename, index=False)
            self.logger.info(f"💾 Saved scraped data to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"❌ Failed to save data: {str(e)}")
            return False
    
    def get_sample_data(self) -> pd.DataFrame:
        """
        Get sample data for testing (fallback if scraping fails)
        """
        self.logger.info("📝 Creating sample data for testing")
        
        sample_data = [
            {
                'username': 'sample_account',
                'post_id': 'sample_1',
                'url': 'https://instagram.com/p/sample1',
                'caption': 'This AI tool will change everything! Here\'s how it works... #ai #productivity',
                'likes': 15420,
                'comments': 892,
                'views': 245000,
                'video_url': 'https://example.com/video1.mp4',
                'timestamp': '2024-01-01T10:00:00Z',
                'hashtags': 'ai, productivity, tech',
                'engagement_rate': 0.067,
                'scraped_at': datetime.now().isoformat()
            },
            {
                'username': 'sample_account',
                'post_id': 'sample_2', 
                'url': 'https://instagram.com/p/sample2',
                'caption': 'Most people don\'t know this ChatGPT trick... Watch this! #chatgpt #ai',
                'likes': 8934,
                'comments': 445,
                'views': 156000,
                'video_url': 'https://example.com/video2.mp4',
                'timestamp': '2024-01-02T14:30:00Z',
                'hashtags': 'chatgpt, ai, tips',
                'engagement_rate': 0.060,
                'scraped_at': datetime.now().isoformat()
            }
        ]
        
        return pd.DataFrame(sample_data)