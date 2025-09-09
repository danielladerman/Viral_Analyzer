"""
Ranking and categorization utilities for the Multi-Specialist Framework
"""

from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from .models import Creator, Post, TranscriptionJob, ContentAnalysis
import logging

logger = logging.getLogger(__name__)

class CreatorCategorizer:
    """Categorize creators based on their content patterns"""
    
    @staticmethod
    def categorize_creator(creator: Creator, session: Session) -> Dict[str, Any]:
        """
        Analyze a creator's posts to determine their category and specialization
        
        Returns:
            {
                'category': 'ai_builder' | 'storyteller' | 'marketer' | 'educator' | 'personal',
                'specialization': str,
                'expertise_level': 'expert' | 'intermediate' | 'emerging',
                'confidence': float
            }
        """
        # Get creator's posts for analysis
        posts = session.query(Post).filter_by(creator_id=creator.id).limit(20).all()
        
        if not posts:
            return {
                'category': 'unknown',
                'specialization': 'unknown',
                'expertise_level': 'unknown',
                'confidence': 0.0
            }
        
        # Analyze content patterns
        category_scores = {
            'ai_builder': 0,
            'storyteller': 0,
            'marketer': 0,
            'educator': 0,
            'personal': 0
        }
        
        for post in posts:
            # Check caption for keywords
            caption = (post.caption or '').lower()
            
            # AI Builder indicators
            ai_keywords = ['ai', 'artificial intelligence', 'machine learning', 'gpt', 'chatgpt', 'automation', 
                          'no-code', 'api', 'tech', 'build', 'tool', 'app', 'software', 'code']
            category_scores['ai_builder'] += sum(1 for keyword in ai_keywords if keyword in caption)
            
            # Storyteller indicators
            story_keywords = ['story', 'once', 'imagine', 'picture this', 'let me tell you', 'narrative',
                            'character', 'journey', 'plot', 'twist', 'ending', 'beginning']
            category_scores['storyteller'] += sum(1 for keyword in story_keywords if keyword in caption)
            
            # Marketer indicators
            marketing_keywords = ['growth', 'strategy', 'marketing', 'sales', 'conversion', 'funnel',
                                'leads', 'roi', 'kpi', 'analytics', 'audience', 'engagement', 'brand']
            category_scores['marketer'] += sum(1 for keyword in marketing_keywords if keyword in caption)
            
            # Educator indicators
            education_keywords = ['learn', 'teach', 'tutorial', 'guide', 'how to', 'step by step',
                                'lesson', 'course', 'tips', 'tricks', 'method', 'technique']
            category_scores['educator'] += sum(1 for keyword in education_keywords if keyword in caption)
            
            # Personal brand indicators
            personal_keywords = ['my', 'i', 'personal', 'journey', 'experience', 'life', 'behind the scenes']
            category_scores['personal'] += sum(1 for keyword in personal_keywords if keyword in caption)
        
        # Determine primary category
        primary_category = max(category_scores, key=category_scores.get)
        max_score = category_scores[primary_category]
        total_indicators = sum(category_scores.values())
        
        # Calculate confidence
        confidence = max_score / max(total_indicators, 1)
        
        # Determine expertise level based on engagement and consistency
        avg_engagement = sum(post.engagement_rate for post in posts) / len(posts)
        expertise_level = 'expert' if avg_engagement > 0.10 else 'intermediate' if avg_engagement > 0.05 else 'emerging'
        
        # Determine specialization based on category
        specializations = {
            'ai_builder': 'trend_analysis' if 'trend' in caption else 'tool_building',
            'storyteller': 'narrative_hooks' if any('hook' in p.caption.lower() for p in posts if p.caption) else 'personal_stories',
            'marketer': 'growth_hacking' if 'growth' in caption else 'content_strategy',
            'educator': 'tutorials' if 'tutorial' in caption else 'concepts',
            'personal': 'lifestyle' if 'life' in caption else 'journey'
        }
        
        return {
            'category': primary_category,
            'specialization': specializations.get(primary_category, 'general'),
            'expertise_level': expertise_level,
            'confidence': confidence
        }

class PostRanker:
    """Rank posts by performance within categories and creators"""
    
    @staticmethod
    def rank_posts_by_views(session: Session, limit: int = 10) -> List[Post]:
        """Get top posts by views across all creators"""
        return session.query(Post).order_by(desc(Post.views)).limit(limit).all()
    
    @staticmethod
    def rank_posts_by_category(session: Session, category: str, limit: int = 10) -> List[Post]:
        """Get top posts within a specific creator category"""
        return (session.query(Post)
                .join(Creator)
                .filter(Creator.category == category)
                .order_by(desc(Post.views))
                .limit(limit)
                .all())
    
    @staticmethod
    def rank_posts_by_creator(session: Session, creator_id: int, limit: int = 10) -> List[Post]:
        """Get top posts for a specific creator"""
        return (session.query(Post)
                .filter_by(creator_id=creator_id)
                .order_by(desc(Post.views))
                .limit(limit)
                .all())
    
    @staticmethod
    def update_performance_rankings(session: Session):
        """Update performance rankings for all posts"""
        logger.info("🎯 Updating performance rankings...")
        
        # Update category rankings
        categories = session.query(Creator.category).distinct().all()
        
        for (category,) in categories:
            if not category:
                continue
                
            posts = (session.query(Post)
                    .join(Creator)
                    .filter(Creator.category == category)
                    .order_by(desc(Post.views))
                    .all())
            
            for rank, post in enumerate(posts, 1):
                post.performance_rank_category = rank
        
        # Update creator rankings
        creators = session.query(Creator).all()
        
        for creator in creators:
            posts = (session.query(Post)
                    .filter_by(creator_id=creator.id)
                    .order_by(desc(Post.views))
                    .all())
            
            for rank, post in enumerate(posts, 1):
                post.performance_rank_creator = rank
        
        session.commit()
        logger.info("✅ Performance rankings updated!")

class TranscriptionManager:
    """Manage Whisper transcription jobs for top posts"""
    
    @staticmethod
    def queue_top_posts_for_transcription(session: Session, posts_per_creator: int = 10):
        """Queue top performing video posts for transcription"""
        logger.info(f"📝 Queuing top {posts_per_creator} posts per creator for transcription...")
        
        creators = session.query(Creator).all()
        jobs_queued = 0
        
        for creator in creators:
            # Get top video posts for this creator
            top_posts = (session.query(Post)
                        .filter_by(creator_id=creator.id)
                        .filter(Post.post_type == 'Video')
                        .filter(Post.video_url.isnot(None))
                        .filter(Post.transcription_status == 'pending')
                        .order_by(desc(Post.views))
                        .limit(posts_per_creator)
                        .all())
            
            for rank, post in enumerate(top_posts, 1):
                # Check if transcription job already exists
                existing_job = (session.query(TranscriptionJob)
                              .filter_by(post_id=post.id)
                              .first())
                
                if not existing_job:
                    # Create transcription job
                    job = TranscriptionJob(
                        post_id=post.id,
                        priority=10 - rank,  # Higher rank = higher priority
                        audio_url=post.video_url,
                        status='queued'
                    )
                    session.add(job)
                    
                    # Update post status
                    post.transcription_status = 'queued'
                    jobs_queued += 1
        
        session.commit()
        logger.info(f"✅ Queued {jobs_queued} transcription jobs!")
        
        return jobs_queued
    
    @staticmethod
    def get_next_transcription_job(session: Session) -> Optional[TranscriptionJob]:
        """Get the next transcription job to process"""
        return (session.query(TranscriptionJob)
                .filter_by(status='queued')
                .order_by(desc(TranscriptionJob.priority))
                .first())

def initialize_creator_categories(session: Session):
    """Initialize categories for existing creators"""
    logger.info("🏷️ Initializing creator categories...")
    
    categorizer = CreatorCategorizer()
    creators = session.query(Creator).filter(Creator.category.is_(None)).all()
    
    for creator in creators:
        result = categorizer.categorize_creator(creator, session)
        
        creator.category = result['category']
        creator.specialization = result['specialization'] 
        creator.expertise_level = result['expertise_level']
        
        logger.info(f"📋 Categorized @{creator.username} as {result['category']} ({result['specialization']})")
    
    session.commit()
    logger.info("✅ Creator categorization complete!")

def update_all_rankings(session: Session):
    """Update all rankings and queue transcriptions"""
    logger.info("🚀 Starting comprehensive ranking update...")
    
    # Update performance rankings
    PostRanker.update_performance_rankings(session)
    
    # Queue transcriptions for top posts
    TranscriptionManager.queue_top_posts_for_transcription(session)
    
    logger.info("✅ All rankings and transcription jobs updated!")