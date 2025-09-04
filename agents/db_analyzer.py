"""
Database-Driven Pattern Analyzer
Enhanced analyzer that works with accumulated database data
"""

import logging
import pandas as pd
import json
from typing import Dict, List, Tuple, Any, Optional
from datetime import datetime, timedelta
from collections import Counter
import openai
from sqlalchemy import func, desc

# Import database models
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from database import db_manager, Creator, Post, Pattern, PatternExample, Hashtag, AnalysisSession
import config

class DatabasePatternAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    
    def analyze_cross_creator_patterns(self, min_posts_per_creator: int = 5) -> Dict[str, Any]:
        """
        Analyze viral patterns across all creators in database
        """
        self.logger.info("🔍 Analyzing cross-creator viral patterns")
        
        session = db_manager.get_session()
        try:
            # Get creators with sufficient data
            creators_query = session.query(Creator).join(Post).group_by(Creator.id).having(
                func.count(Post.id) >= min_posts_per_creator
            )
            creators = creators_query.all()
            
            self.logger.info(f"📊 Analyzing {len(creators)} creators with {min_posts_per_creator}+ posts")
            
            analysis_results = {
                'summary': {
                    'creators_analyzed': len(creators),
                    'analysis_date': datetime.now().isoformat(),
                    'min_posts_threshold': min_posts_per_creator
                },
                'engagement_patterns': {},
                'content_patterns': {},
                'viral_insights': {},
                'niche_analysis': {}
            }
            
            # Analyze engagement patterns
            engagement_analysis = self._analyze_engagement_patterns(session)
            analysis_results['engagement_patterns'] = engagement_analysis
            
            # Analyze content patterns
            content_analysis = self._analyze_content_patterns(session)
            analysis_results['content_patterns'] = content_analysis
            
            # Analyze by niche
            niche_analysis = self._analyze_by_niche(session)
            analysis_results['niche_analysis'] = niche_analysis
            
            # Generate viral insights using AI
            viral_insights = self._generate_cross_creator_insights(session)
            analysis_results['viral_insights'] = viral_insights
            
            # Update patterns in database
            self._update_pattern_database(session, analysis_results)
            
            self.logger.info("✅ Cross-creator pattern analysis complete")
            return analysis_results
            
        except Exception as e:
            self.logger.error(f"❌ Cross-creator analysis failed: {str(e)}")
            return {}
        finally:
            session.close()
    
    def _analyze_engagement_patterns(self, session) -> Dict[str, Any]:
        """Analyze engagement rate patterns across all posts"""
        
        # Get engagement statistics
        eng_stats = session.query(
            func.avg(Post.engagement_rate).label('avg_engagement'),
            func.max(Post.engagement_rate).label('max_engagement'),
            func.min(Post.engagement_rate).label('min_engagement'),
            func.count(Post.id).label('total_posts')
        ).first()
        
        # Engagement rate distribution
        viral_posts = session.query(Post).filter(Post.is_viral == True).count()
        high_eng_posts = session.query(Post).filter(Post.engagement_rate >= 0.1).count()
        medium_eng_posts = session.query(Post).filter(
            Post.engagement_rate >= 0.05, Post.engagement_rate < 0.1
        ).count()
        
        # Best performing content types
        type_performance = session.query(
            Post.post_type,
            func.avg(Post.engagement_rate).label('avg_engagement'),
            func.count(Post.id).label('count')
        ).group_by(Post.post_type).order_by(desc('avg_engagement')).all()
        
        return {
            'overall_stats': {
                'average_engagement': float(eng_stats.avg_engagement or 0),
                'max_engagement': float(eng_stats.max_engagement or 0),
                'total_posts': int(eng_stats.total_posts or 0)
            },
            'engagement_distribution': {
                'viral_posts': viral_posts,
                'high_engagement': high_eng_posts,
                'medium_engagement': medium_eng_posts,
                'viral_rate': viral_posts / (eng_stats.total_posts or 1)
            },
            'content_type_performance': [
                {
                    'type': row.post_type,
                    'avg_engagement': float(row.avg_engagement),
                    'post_count': int(row.count)
                }
                for row in type_performance
            ]
        }
    
    def _analyze_content_patterns(self, session) -> Dict[str, Any]:
        """Analyze content patterns that drive engagement"""
        
        # Get top performing posts
        top_posts = session.query(Post).filter(
            Post.engagement_rate > 0.1
        ).order_by(desc(Post.engagement_rate)).limit(50).all()
        
        # Analyze caption patterns
        caption_insights = self._analyze_captions(top_posts)
        
        # Analyze hashtag performance
        hashtag_analysis = self._analyze_hashtag_performance(session)
        
        # Content length analysis
        length_analysis = self._analyze_content_length(session)
        
        return {
            'caption_insights': caption_insights,
            'hashtag_analysis': hashtag_analysis,
            'length_analysis': length_analysis,
            'top_posts_sample': [
                {
                    'engagement_rate': post.engagement_rate,
                    'caption_preview': (post.caption or '')[:100] + '...',
                    'post_type': post.post_type,
                    'likes': post.likes,
                    'comments': post.comments
                }
                for post in top_posts[:5]
            ]
        }
    
    def _analyze_captions(self, posts: List[Post]) -> Dict[str, Any]:
        """Analyze caption patterns in high-performing posts"""
        
        captions = [post.caption or '' for post in posts if post.caption]
        if not captions:
            return {'patterns': []}
        
        # Look for common patterns
        patterns = {
            'comment_cta': 0,
            'question_hooks': 0,
            'shock_words': 0,
            'benefit_focused': 0,
            'urgency_language': 0
        }
        
        shock_words = ['insane', 'crazy', 'mind-blowing', 'incredible', 'shocking', 'unbelievable']
        question_starts = ['did you know', 'have you ever', 'what if', 'why do', 'how to']
        benefit_words = ['free', 'save', 'get', 'learn', 'discover', 'unlock']
        urgency_words = ['now', 'today', 'immediately', 'limited', 'before', 'hurry']
        
        for caption in captions:
            caption_lower = caption.lower()
            
            if 'comment' in caption_lower and any(word in caption_lower for word in ['"', 'word', 'below']):
                patterns['comment_cta'] += 1
            
            if any(starter in caption_lower for starter in question_starts):
                patterns['question_hooks'] += 1
            
            if any(word in caption_lower for word in shock_words):
                patterns['shock_words'] += 1
            
            if any(word in caption_lower for word in benefit_words):
                patterns['benefit_focused'] += 1
            
            if any(word in caption_lower for word in urgency_words):
                patterns['urgency_language'] += 1
        
        # Calculate percentages
        total_posts = len(captions)
        pattern_percentages = {
            pattern: (count / total_posts) * 100
            for pattern, count in patterns.items()
        }
        
        return {
            'patterns': pattern_percentages,
            'total_analyzed': total_posts,
            'most_effective_patterns': sorted(
                pattern_percentages.items(), 
                key=lambda x: x[1], 
                reverse=True
            )[:3]
        }
    
    def _analyze_hashtag_performance(self, session) -> Dict[str, Any]:
        """Analyze hashtag usage and performance"""
        
        # Get posts with hashtags and high engagement
        posts_with_hashtags = session.query(Post).filter(
            Post.hashtags != None,
            Post.hashtags != '',
            Post.engagement_rate > 0.05
        ).all()
        
        hashtag_performance = Counter()
        hashtag_engagement = {}
        
        for post in posts_with_hashtags:
            hashtags = [tag.strip().lower() for tag in (post.hashtags or '').split(',') if tag.strip()]
            
            for hashtag in hashtags:
                hashtag_performance[hashtag] += 1
                
                if hashtag not in hashtag_engagement:
                    hashtag_engagement[hashtag] = []
                hashtag_engagement[hashtag].append(post.engagement_rate)
        
        # Calculate average engagement per hashtag
        hashtag_avg_engagement = {
            tag: sum(engagements) / len(engagements)
            for tag, engagements in hashtag_engagement.items()
            if len(engagements) >= 2  # Minimum 2 uses to be meaningful
        }
        
        return {
            'most_used_hashtags': hashtag_performance.most_common(10),
            'highest_performing_hashtags': sorted(
                hashtag_avg_engagement.items(),
                key=lambda x: x[1],
                reverse=True
            )[:10],
            'total_unique_hashtags': len(hashtag_performance)
        }
    
    def _analyze_content_length(self, session) -> Dict[str, Any]:
        """Analyze optimal content length for engagement"""
        
        posts_with_captions = session.query(Post).filter(
            Post.caption != None,
            Post.caption != ''
        ).all()
        
        length_buckets = {
            'short (0-100)': [],
            'medium (100-300)': [],
            'long (300-500)': [],
            'very_long (500+)': []
        }
        
        for post in posts_with_captions:
            caption_length = len(post.caption or '')
            
            if caption_length <= 100:
                length_buckets['short (0-100)'].append(post.engagement_rate)
            elif caption_length <= 300:
                length_buckets['medium (100-300)'].append(post.engagement_rate)
            elif caption_length <= 500:
                length_buckets['long (300-500)'].append(post.engagement_rate)
            else:
                length_buckets['very_long (500+)'].append(post.engagement_rate)
        
        # Calculate average engagement for each length bucket
        length_performance = {}
        for bucket, engagements in length_buckets.items():
            if engagements:
                length_performance[bucket] = {
                    'avg_engagement': sum(engagements) / len(engagements),
                    'post_count': len(engagements)
                }
            else:
                length_performance[bucket] = {'avg_engagement': 0, 'post_count': 0}
        
        return length_performance
    
    def _analyze_by_niche(self, session) -> Dict[str, Any]:
        """Analyze performance by creator niche"""
        
        niche_stats = session.query(
            Creator.niche,
            func.avg(Post.engagement_rate).label('avg_engagement'),
            func.count(Post.id).label('post_count'),
            func.sum(Post.is_viral).label('viral_count')
        ).join(Post).group_by(Creator.niche).order_by(desc('avg_engagement')).all()
        
        return {
            'niche_performance': [
                {
                    'niche': row.niche,
                    'avg_engagement': float(row.avg_engagement or 0),
                    'post_count': int(row.post_count),
                    'viral_count': int(row.viral_count or 0),
                    'viral_rate': float(row.viral_count or 0) / max(int(row.post_count), 1)
                }
                for row in niche_stats
            ]
        }
    
    def _generate_cross_creator_insights(self, session) -> Dict[str, Any]:
        """Generate AI-powered insights from cross-creator data"""
        
        # Get sample of top performing posts
        top_posts = session.query(Post).join(Creator).filter(
            Post.engagement_rate > 0.1
        ).order_by(desc(Post.engagement_rate)).limit(15).all()
        
        if not top_posts:
            return {'insights': 'Insufficient high-performing data for AI analysis'}
        
        # Create prompt for AI analysis
        prompt = self._create_insights_prompt(session, top_posts)
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL_GPT4,
                messages=[
                    {
                        "role": "system", 
                        "content": "You are a viral content strategist analyzing cross-creator patterns to identify universal viral principles."
                    },
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=1500
            )
            
            insights = response.choices[0].message.content
            return {'ai_insights': insights}
            
        except Exception as e:
            self.logger.error(f"❌ AI insights generation failed: {str(e)}")
            return {'ai_insights': 'AI analysis unavailable'}
    
    def _create_insights_prompt(self, session, top_posts: List[Post]) -> str:
        """Create prompt for AI-powered insights generation"""
        
        # Get database stats
        total_posts = session.query(Post).count()
        total_creators = session.query(Creator).count()
        viral_posts = session.query(Post).filter(Post.is_viral == True).count()
        
        prompt = f"""
        Analyze this cross-creator viral content database to identify universal viral principles:

        DATABASE OVERVIEW:
        - {total_creators} creators analyzed
        - {total_posts} total posts
        - {viral_posts} viral posts identified
        - Analysis spans multiple niches: AI tools, productivity, personal branding, tech

        TOP PERFORMING POSTS SAMPLE:
        """
        
        for i, post in enumerate(top_posts, 1):
            creator = session.query(Creator).filter_by(id=post.creator_id).first()
            prompt += f"""
        {i}. @{creator.username} ({creator.niche}) - {post.engagement_rate:.1%} engagement
           Caption: {(post.caption or '')[:150]}...
           Type: {post.post_type} | Likes: {post.likes:,} | Comments: {post.comments:,}
        """
        
        prompt += """
        
        ANALYSIS REQUIREMENTS:
        1. UNIVERSAL VIRAL PATTERNS: What content structures work across all creators?
        2. PSYCHOLOGICAL TRIGGERS: Which emotional triggers drive the highest engagement?
        3. HOOK STRATEGIES: What opening techniques consistently capture attention?
        4. CALL-TO-ACTION: Which CTAs generate the most engagement?
        5. NICHE ADAPTATION: How do successful creators adapt universal patterns to their niche?

        Provide specific, actionable insights that could be applied by any content creator.
        Focus on patterns that appear across multiple creators, not individual creator strategies.
        """
        
        return prompt
    
    def _update_pattern_database(self, session, analysis_results: Dict[str, Any]):
        """Update the patterns table with discovered insights"""
        
        # Extract key patterns from analysis
        patterns_to_add = []
        
        # Content patterns
        if 'content_patterns' in analysis_results:
            caption_insights = analysis_results['content_patterns'].get('caption_insights', {})
            
            for pattern_name, percentage in caption_insights.get('most_effective_patterns', []):
                if percentage > 30:  # Only add patterns that appear in 30%+ of viral content
                    patterns_to_add.append({
                        'pattern_type': 'hook_type',
                        'pattern_name': pattern_name.replace('_', ' ').title(),
                        'description': f'Pattern appearing in {percentage:.1f}% of high-performing content',
                        'effectiveness_score': percentage / 100,
                        'confidence_level': 'high' if percentage > 50 else 'medium'
                    })
        
        # Add patterns to database
        for pattern_data in patterns_to_add:
            existing = session.query(Pattern).filter_by(
                pattern_name=pattern_data['pattern_name']
            ).first()
            
            if not existing:
                pattern = Pattern(**pattern_data)
                session.add(pattern)
        
        try:
            session.commit()
            self.logger.info(f"✅ Added {len(patterns_to_add)} new patterns to database")
        except Exception as e:
            session.rollback()
            self.logger.error(f"❌ Error updating patterns: {str(e)}")
    
    def analyze_creator_evolution(self, username: str, time_window_days: int = 90) -> Dict[str, Any]:
        """Analyze how a creator's content performance has evolved over time"""
        
        session = db_manager.get_session()
        try:
            creator = session.query(Creator).filter_by(username=username).first()
            if not creator:
                return {'error': f'Creator @{username} not found'}
            
            # Get posts within time window
            cutoff_date = datetime.now() - timedelta(days=time_window_days)
            posts = session.query(Post).filter(
                Post.creator_id == creator.id,
                Post.timestamp >= cutoff_date
            ).order_by(Post.timestamp).all()
            
            if len(posts) < 3:
                return {'error': 'Insufficient data for trend analysis'}
            
            # Analyze trends
            trend_analysis = {
                'creator': username,
                'time_window_days': time_window_days,
                'posts_analyzed': len(posts),
                'engagement_trend': self._calculate_engagement_trend(posts),
                'content_evolution': self._analyze_content_evolution(posts),
                'viral_trajectory': self._analyze_viral_trajectory(posts)
            }
            
            return trend_analysis
            
        except Exception as e:
            self.logger.error(f"❌ Creator evolution analysis failed: {str(e)}")
            return {'error': str(e)}
        finally:
            session.close()
    
    def _calculate_engagement_trend(self, posts: List[Post]) -> Dict[str, Any]:
        """Calculate engagement rate trend over time"""
        
        # Split posts into early and recent halves
        mid_point = len(posts) // 2
        early_posts = posts[:mid_point]
        recent_posts = posts[mid_point:]
        
        early_avg = sum(p.engagement_rate for p in early_posts) / len(early_posts)
        recent_avg = sum(p.engagement_rate for p in recent_posts) / len(recent_posts)
        
        trend = 'improving' if recent_avg > early_avg * 1.1 else 'declining' if recent_avg < early_avg * 0.9 else 'stable'
        
        return {
            'early_avg_engagement': early_avg,
            'recent_avg_engagement': recent_avg,
            'trend_direction': trend,
            'improvement_factor': recent_avg / early_avg if early_avg > 0 else 0
        }
    
    def _analyze_content_evolution(self, posts: List[Post]) -> Dict[str, Any]:
        """Analyze how content style has evolved"""
        
        # Analyze caption length evolution
        early_lengths = [len(p.caption or '') for p in posts[:len(posts)//2]]
        recent_lengths = [len(p.caption or '') for p in posts[len(posts)//2:]]
        
        early_avg_length = sum(early_lengths) / len(early_lengths) if early_lengths else 0
        recent_avg_length = sum(recent_lengths) / len(recent_lengths) if recent_lengths else 0
        
        return {
            'caption_length_evolution': {
                'early_avg_length': early_avg_length,
                'recent_avg_length': recent_avg_length,
                'length_trend': 'longer' if recent_avg_length > early_avg_length * 1.2 else 'shorter' if recent_avg_length < early_avg_length * 0.8 else 'stable'
            }
        }
    
    def _analyze_viral_trajectory(self, posts: List[Post]) -> Dict[str, Any]:
        """Analyze viral hit frequency and trajectory"""
        
        viral_posts = [p for p in posts if p.is_viral]
        
        return {
            'viral_hit_rate': len(viral_posts) / len(posts),
            'viral_posts_count': len(viral_posts),
            'most_viral_post': {
                'engagement_rate': max((p.engagement_rate for p in viral_posts), default=0),
                'caption_preview': (max(viral_posts, key=lambda p: p.engagement_rate).caption or '')[:100] + '...' if viral_posts else ''
            }
        }