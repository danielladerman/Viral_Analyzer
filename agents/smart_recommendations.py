"""
Smart Recommendations System for Content Planning
Uses AI to suggest optimal content strategies based on multi-specialist analysis
"""

import logging
import json
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from database.models import Creator, Post, ContentAnalysis, ScriptGeneration
from agents.specialist_analyzers import run_all_specialist_analyses
from agents.personal_knowledge_ai import PersonalKnowledgeAI, UserProfile
import openai
import config

logger = logging.getLogger(__name__)

class SmartRecommendationEngine:
    """
    AI-powered recommendation system that analyzes patterns, trends, and user preferences
    to suggest optimal content strategies
    """
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.personal_ai = PersonalKnowledgeAI()
    
    def generate_content_calendar(self, session: Session, user_profile: Optional[UserProfile] = None, days_ahead: int = 7) -> Dict[str, Any]:
        """Generate a smart content calendar based on trending topics and optimal timing"""
        logger.info(f"📅 Generating {days_ahead}-day content calendar...")
        
        # Get current insights
        specialist_insights = run_all_specialist_analyses(session)
        trending_topics = self._extract_trending_topics(specialist_insights)
        viral_patterns = self._extract_viral_patterns(specialist_insights)
        
        # Analyze optimal posting times from database
        optimal_times = self._analyze_optimal_posting_times(session)
        
        # Generate calendar
        calendar = []
        
        for day in range(days_ahead):
            target_date = datetime.now() + timedelta(days=day)
            
            # Select topic for this day
            day_topic = self._select_daily_topic(trending_topics, day, days_ahead)
            
            # Select optimal posting time
            optimal_time = optimal_times.get(target_date.strftime('%A'), '10:00 AM')
            
            # Generate content suggestion
            content_suggestion = self._generate_daily_content_suggestion(
                session, day_topic, viral_patterns, user_profile
            )
            
            calendar_item = {
                "date": target_date.strftime('%Y-%m-%d'),
                "day_of_week": target_date.strftime('%A'),
                "optimal_posting_time": optimal_time,
                "suggested_topic": day_topic,
                "content_strategy": content_suggestion,
                "expected_performance": self._predict_performance(session, content_suggestion),
                "backup_topics": trending_topics[1:4] if len(trending_topics) > 1 else []
            }
            
            calendar.append(calendar_item)
        
        return {
            "calendar": calendar,
            "overall_strategy": self._generate_weekly_strategy(calendar, user_profile),
            "performance_predictions": self._calculate_weekly_predictions(calendar),
            "optimization_tips": self._generate_optimization_tips(calendar, session)
        }
    
    def analyze_content_gaps(self, session: Session, user_profile: Optional[UserProfile] = None) -> Dict[str, Any]:
        """Identify content gaps and opportunities"""
        logger.info("🔍 Analyzing content gaps and opportunities...")
        
        # Analyze current content landscape
        specialist_insights = run_all_specialist_analyses(session)
        
        # Identify underserved topics
        all_topics = self._extract_all_topics(specialist_insights)
        high_potential_topics = [t for t in all_topics if t.get('trend_score', 0) > 0.7]
        
        # Analyze competitor gaps
        competitor_gaps = self._identify_competitor_gaps(session)
        
        # Cross-category opportunities
        cross_opportunities = specialist_insights.get('analyses', {}).get('cross_category', {}).get('recommendations', [])
        
        # Generate gap analysis
        prompt = f"""
        Analyze these content opportunities and gaps:
        
        HIGH POTENTIAL TOPICS:
        {json.dumps(high_potential_topics[:10], indent=2)}
        
        COMPETITOR GAPS:
        {json.dumps(competitor_gaps, indent=2)}
        
        CROSS-CATEGORY OPPORTUNITIES:
        {json.dumps(cross_opportunities, indent=2)}
        
        USER PROFILE:
        {self._build_user_context(user_profile) if user_profile else "General AI content creator"}
        
        Identify the top 5 content gaps with highest opportunity scores.
        
        Respond in JSON format:
        {{
            "top_opportunities": [
                {{
                    "topic": "Specific topic/niche",
                    "opportunity_score": 0.9,
                    "reason": "Why this is a high opportunity",
                    "content_angle": "Unique angle to take",
                    "target_audience": "Who would engage with this",
                    "expected_engagement": 0.08,
                    "competition_level": "low",
                    "content_types": ["tutorial", "case_study"],
                    "urgency": "high"
                }}
            ],
            "content_strategies": [
                {{
                    "strategy": "Blue ocean strategy",
                    "description": "Target underserved niches",
                    "topics": ["topic1", "topic2"],
                    "expected_impact": "25% engagement boost"
                }}
            ],
            "timing_recommendations": [
                "Best time to create content about topic X",
                "Seasonal opportunities coming up"
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"❌ Gap analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def recommend_viral_strategies(self, session: Session, user_goal: str, user_profile: Optional[UserProfile] = None) -> Dict[str, Any]:
        """Recommend specific viral strategies based on current trends and user goals"""
        logger.info(f"🚀 Generating viral strategies for goal: {user_goal}")
        
        # Get specialist insights
        specialist_insights = run_all_specialist_analyses(session)
        viral_patterns = self._extract_viral_patterns(specialist_insights)
        cross_insights = specialist_insights.get('analyses', {}).get('cross_category', {})
        
        # Analyze top performing posts for pattern recognition
        top_posts = self._get_top_performing_posts(session, limit=20)
        
        prompt = f"""
        Based on this viral content analysis, recommend specific strategies for this goal:
        
        USER GOAL: {user_goal}
        
        USER PROFILE:
        {self._build_user_context(user_profile) if user_profile else "General content creator"}
        
        VIRAL PATTERNS FROM TOP POSTS:
        {json.dumps(viral_patterns[:5], indent=2)}
        
        CROSS-CATEGORY INSIGHTS:
        {json.dumps(cross_insights, indent=2)}
        
        TOP PERFORMING POSTS ANALYSIS:
        {json.dumps([{'caption': p.caption[:100], 'engagement_rate': p.engagement_rate, 'views': p.views} for p in top_posts[:5]], indent=2)}
        
        Create specific, actionable viral strategies.
        
        Respond in JSON format:
        {{
            "primary_strategy": {{
                "name": "Content Series Strategy",
                "description": "Detailed strategy description",
                "viral_potential": 0.8,
                "effort_required": "medium",
                "timeline": "2-4 weeks",
                "key_tactics": ["tactic1", "tactic2"],
                "content_ideas": [
                    {{
                        "title": "Specific content idea",
                        "hook": "Opening hook to use",
                        "content_type": "tutorial",
                        "predicted_engagement": 0.12
                    }}
                ]
            }},
            "secondary_strategies": [
                {{
                    "name": "Strategy 2",
                    "viral_potential": 0.7,
                    "timeline": "1-2 weeks"
                }}
            ],
            "quick_wins": [
                {{
                    "action": "Specific action to take",
                    "expected_result": "What this will achieve",
                    "time_to_implement": "1 day"
                }}
            ],
            "long_term_plays": [
                {{
                    "strategy": "Long-term approach",
                    "expected_impact": "Significant growth over 3-6 months",
                    "milestones": ["milestone1", "milestone2"]
                }}
            ],
            "success_metrics": [
                "Metric to track success",
                "Another important metric"
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"❌ Viral strategy generation failed: {str(e)}")
            return {"error": str(e)}
    
    def suggest_content_optimizations(self, session: Session, content_history: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze past content performance and suggest optimizations"""
        logger.info("📊 Analyzing content performance for optimization suggestions...")
        
        if not content_history:
            # Get recent script generations from database
            recent_scripts = session.query(ScriptGeneration).order_by(desc(ScriptGeneration.created_at)).limit(10).all()
            content_history = [
                {
                    "script": script.generated_script,
                    "hook": script.hook_used,
                    "estimated_performance": script.estimated_performance,
                    "confidence": script.confidence_score
                }
                for script in recent_scripts
            ]
        
        if not content_history:
            return {"error": "No content history available for analysis"}
        
        # Analyze patterns in high vs low performing content
        prompt = f"""
        Analyze this content performance data and suggest specific optimizations:
        
        CONTENT HISTORY:
        {json.dumps(content_history, indent=2)}
        
        Look for patterns in:
        1. High-performing vs low-performing hooks
        2. Content structure effectiveness
        3. Topic selection success rates
        4. Engagement prediction accuracy
        
        Provide actionable optimization recommendations.
        
        Respond in JSON format:
        {{
            "performance_analysis": {{
                "top_performing_elements": ["element1", "element2"],
                "underperforming_areas": ["area1", "area2"],
                "success_patterns": ["pattern1", "pattern2"]
            }},
            "optimization_recommendations": [
                {{
                    "category": "Hook Optimization",
                    "current_issue": "Hooks are too generic",
                    "recommendation": "Use more specific pain points",
                    "expected_improvement": "15% engagement boost",
                    "implementation": "Start hooks with specific scenarios"
                }}
            ],
            "content_formula_improvements": {{
                "hook_templates": ["Template 1: [Specific pain point] + [Trending solution]"],
                "story_structures": ["Structure that works best for this user"],
                "cta_optimizations": ["Better CTA approaches"]
            }},
            "next_content_suggestions": [
                {{
                    "topic": "Suggested topic",
                    "angle": "Unique angle based on what works",
                    "predicted_success": 0.85
                }}
            ]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"❌ Content optimization analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def _extract_trending_topics(self, specialist_insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract trending topics from specialist analysis"""
        ai_insights = specialist_insights.get('analyses', {}).get('ai_builder', {})
        trending = ai_insights.get('trending_topics', {}).get('trending_topics', [])
        return trending
    
    def _extract_viral_patterns(self, specialist_insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract viral patterns from specialist analysis"""
        ai_insights = specialist_insights.get('analyses', {}).get('ai_builder', {})
        patterns = ai_insights.get('viral_patterns', {}).get('viral_hooks', [])
        return patterns
    
    def _extract_all_topics(self, specialist_insights: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract all topics from all specialist categories"""
        all_topics = []
        
        # AI Builder topics
        ai_topics = self._extract_trending_topics(specialist_insights)
        all_topics.extend(ai_topics)
        
        # Add topics from other categories when they have data
        # This would expand as we get more diverse creator data
        
        return all_topics
    
    def _analyze_optimal_posting_times(self, session: Session) -> Dict[str, str]:
        """Analyze when posts perform best"""
        # For now, return optimal times based on general social media research
        # In the future, this would analyze actual post performance data
        return {
            'Monday': '9:00 AM',
            'Tuesday': '10:00 AM', 
            'Wednesday': '11:00 AM',
            'Thursday': '10:00 AM',
            'Friday': '9:00 AM',
            'Saturday': '2:00 PM',
            'Sunday': '3:00 PM'
        }
    
    def _select_daily_topic(self, trending_topics: List[Dict[str, Any]], day: int, total_days: int) -> Dict[str, Any]:
        """Select the best topic for a specific day"""
        if not trending_topics:
            return {"topic": "AI automation", "trend_score": 0.7}
        
        # Rotate through trending topics
        topic_index = day % len(trending_topics)
        return trending_topics[topic_index]
    
    def _generate_daily_content_suggestion(self, session: Session, topic: Dict[str, Any], viral_patterns: List[Dict[str, Any]], user_profile: Optional[UserProfile]) -> Dict[str, Any]:
        """Generate content suggestion for a specific day"""
        return {
            "content_type": "tutorial",
            "topic": topic.get('topic', 'AI automation'),
            "hook_style": viral_patterns[0].get('hook', 'Problem-solution hook') if viral_patterns else 'Question hook',
            "call_to_action": "Comment your experience",
            "hashtags": ["#AI", "#automation", "#productivity"]
        }
    
    def _predict_performance(self, session: Session, content_suggestion: Dict[str, Any]) -> Dict[str, float]:
        """Predict performance metrics for content suggestion"""
        # Simplified prediction - in practice would use ML model
        return {
            "predicted_engagement": 0.07,
            "viral_potential": 0.6,
            "audience_match": 0.8
        }
    
    def _generate_weekly_strategy(self, calendar: List[Dict[str, Any]], user_profile: Optional[UserProfile]) -> Dict[str, Any]:
        """Generate overall weekly content strategy"""
        return {
            "theme": "AI Automation Week",
            "narrative_arc": "Start with problems, build to solutions, end with results",
            "content_mix": "70% educational, 20% personal stories, 10% promotional",
            "engagement_goals": "Average 8% engagement rate per post"
        }
    
    def _calculate_weekly_predictions(self, calendar: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate performance predictions for the week"""
        total_predicted_engagement = sum(
            day.get('expected_performance', {}).get('predicted_engagement', 0)
            for day in calendar
        )
        
        return {
            "total_weekly_engagement": total_predicted_engagement,
            "average_daily_engagement": total_predicted_engagement / len(calendar),
            "best_performing_day": max(calendar, key=lambda x: x.get('expected_performance', {}).get('predicted_engagement', 0))['date'],
            "growth_potential": "Medium to High"
        }
    
    def _generate_optimization_tips(self, calendar: List[Dict[str, Any]], session: Session) -> List[str]:
        """Generate optimization tips for the content calendar"""
        return [
            "Post at optimal times for your audience timezone",
            "Engage with comments within the first hour of posting",
            "Use trending hashtags but keep them relevant",
            "Cross-promote content across multiple platforms",
            "Track performance and adjust strategy weekly"
        ]
    
    def _identify_competitor_gaps(self, session: Session) -> List[Dict[str, Any]]:
        """Identify gaps in competitor coverage"""
        # Simplified - would analyze competitor content in practice
        return [
            {"gap": "Advanced AI automation tutorials", "opportunity_score": 0.8},
            {"gap": "AI ethics in business", "opportunity_score": 0.7}
        ]
    
    def _build_user_context(self, user_profile: UserProfile) -> str:
        """Build user context for AI prompts"""
        if not user_profile:
            return "General content creator"
        
        return f"""
        Brand Voice: {user_profile.brand_voice}
        Expertise: {user_profile.expertise_areas}
        Target Audience: {user_profile.target_audience}
        Content Goals: {user_profile.content_goals}
        """
    
    def _get_top_performing_posts(self, session: Session, limit: int = 20) -> List[Post]:
        """Get top performing posts for analysis"""
        return session.query(Post).order_by(desc(Post.engagement_rate)).limit(limit).all()

# Convenience functions
def generate_weekly_recommendations(session: Session, user_goal: str = "Increase engagement") -> Dict[str, Any]:
    """Generate comprehensive weekly recommendations"""
    engine = SmartRecommendationEngine()
    
    # Generate content calendar
    calendar = engine.generate_content_calendar(session, days_ahead=7)
    
    # Analyze content gaps
    gaps = engine.analyze_content_gaps(session)
    
    # Get viral strategies
    viral_strategies = engine.recommend_viral_strategies(session, user_goal)
    
    return {
        "content_calendar": calendar,
        "content_gaps": gaps,
        "viral_strategies": viral_strategies,
        "generated_at": datetime.now().isoformat()
    }

def get_daily_content_suggestion(session: Session) -> Dict[str, Any]:
    """Get a single day content suggestion"""
    engine = SmartRecommendationEngine()
    calendar = engine.generate_content_calendar(session, days_ahead=1)
    
    if calendar['calendar']:
        return calendar['calendar'][0]
    else:
        return {"error": "Could not generate content suggestion"}