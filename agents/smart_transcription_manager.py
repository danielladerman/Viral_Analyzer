"""
Smart Transcription Manager v2.0 - Mathematically sound priority scoring system
Based on Gemini Pro feedback for optimal cost-effectiveness
"""

import logging
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from database.models import Creator, Post, TranscriptionJob

logger = logging.getLogger(__name__)

class SmartTranscriptionManager:
    """
    Advanced transcription manager with normalized scoring system
    Implements mathematically sound priority calculation (0-10 scale)
    """
    
    def __init__(self):
        self.whisper_cost_per_minute = 0.006  # $0.006 per minute
        self.max_monthly_budget = 50.0  # $50/month budget
        
        # Component weights for priority calculation
        self.weights = {
            "performance": 0.4,  # 40% - Raw viral metrics
            "value": 0.3,        # 30% - Learning potential  
            "strategic": 0.2,    # 20% - Business alignment
            "urgency": 0.1       # 10% - Time sensitivity
        }
        
        # Trending keywords for strategic scoring
        self.trending_keywords = [
            "ai", "automation", "productivity", "viral", "growth hack", 
            "tool", "workflow", "efficiency", "scale", "optimize",
            "chatgpt", "claude", "midjourney", "strategy", "framework"
        ]
        
    def calculate_priority_score(self, post: Post, session: Session) -> Dict[str, Any]:
        """Calculate normalized priority score (0-10 scale) using Gemini Pro's methodology"""
        
        # Skip non-video content
        if not post.video_url:
            return {"transcribe": False, "reason": "Not a video post", "priority_score": 0.0}
        
        # Calculate each normalized component (0-10 scale)
        performance_score = self._calculate_performance_score(post)
        value_score = self._calculate_value_score(post)
        strategic_score = self._calculate_strategic_score(post, session)
        urgency_score = self._calculate_urgency_score(post)
        
        # Apply weighted formula to get final priority (0-10)
        final_priority = (
            performance_score * self.weights["performance"] +
            value_score * self.weights["value"] +
            strategic_score * self.weights["strategic"] +
            urgency_score * self.weights["urgency"]
        )
        
        # Only transcribe posts scoring 6.0+ (high quality threshold)
        transcribe = final_priority >= 6.0
        
        # Calculate cost and ROI
        estimated_cost = self._estimate_transcription_cost(post)
        roi_score = (final_priority ** 2) / estimated_cost if estimated_cost > 0 else 0
        
        return {
            "transcribe": transcribe,
            "priority_score": round(final_priority, 2),
            "component_scores": {
                "performance": round(performance_score, 2),
                "value": round(value_score, 2), 
                "strategic": round(strategic_score, 2),
                "urgency": round(urgency_score, 2)
            },
            "estimated_cost": estimated_cost,
            "roi_score": round(roi_score, 1),
            "reason": f"Priority: {final_priority:.2f}/10" if transcribe else f"Low priority: {final_priority:.2f}/10"
        }
    
    def _calculate_performance_score(self, post: Post) -> float:
        """Calculate performance score normalized to 0-10 scale"""
        MAX_POSSIBLE_POINTS = 8.5  # Views(4.0) + Engagement(4.0) + Shares/Saves(0.5)
        
        raw_score = 0.0
        
        # Views scoring (Max 4.0 points)
        if post.views:
            if post.views >= 1000000:     raw_score += 4.0  # 1M+ = Mega viral
            elif post.views >= 500000:    raw_score += 3.5  # 500K+ = Super viral
            elif post.views >= 100000:    raw_score += 3.0  # 100K+ = Very viral
            elif post.views >= 50000:     raw_score += 2.5  # 50K+ = Viral
            elif post.views >= 25000:     raw_score += 2.0  # 25K+ = High performing
            elif post.views >= 10000:     raw_score += 1.5  # 10K+ = Good
        
        # Engagement Rate scoring (Max 4.0 points)
        if post.engagement_rate:
            if post.engagement_rate >= 0.10:     raw_score += 4.0  # 10%+ = Exceptional
            elif post.engagement_rate >= 0.08:   raw_score += 3.5  # 8%+ = Excellent
            elif post.engagement_rate >= 0.05:   raw_score += 3.0  # 5%+ = Very good
            elif post.engagement_rate >= 0.03:   raw_score += 2.5  # 3%+ = Good
            elif post.engagement_rate >= 0.02:   raw_score += 2.0  # 2%+ = Decent
        
        # High-Value Engagement Boost - shares/saves are more valuable (Max 0.5 points)
        # Note: Will need to add shares/saves fields to Post model
        # For now, estimate based on engagement quality
        if post.comments and post.views:
            comment_ratio = post.comments / post.views
            if comment_ratio >= 0.02:      raw_score += 0.5  # Very engaged audience
            elif comment_ratio >= 0.01:    raw_score += 0.3  # Engaged audience
        
        # Normalize to 0-10 scale
        performance_score_10 = (raw_score / MAX_POSSIBLE_POINTS) * 10
        return min(performance_score_10, 10.0)
    
    def _calculate_value_score(self, post: Post) -> float:
        """Calculate learning value score normalized to 0-10 scale"""
        MAX_POSSIBLE_POINTS = 4.0  # Category(3.0) + Expertise(1.0)
        
        raw_score = 0.0
        
        # Creator Category Value (Max 3.0 points)
        category_values = {
            "storyteller": 3.0,  # Highest - rich narrative patterns
            "ai_builder": 2.8,   # High - technical workflows & terminology
            "educator": 2.7,     # High - teaching methodologies
            "marketer": 2.5,     # Good - conversion psychology
            "personal": 1.5      # Lower - general lifestyle content
        }
        raw_score += category_values.get(post.creator.category, 2.0)
        
        # Creator Expertise Level (Max 1.0 points)
        if post.creator.expertise_level == "expert":
            raw_score += 1.0
        elif post.creator.expertise_level == "intermediate":
            raw_score += 0.5
        # else: beginner/unknown = 0 points
        
        # Normalize to 0-10 scale
        value_score_10 = (raw_score / MAX_POSSIBLE_POINTS) * 10
        return min(value_score_10, 10.0)
    
    def _calculate_strategic_score(self, post: Post, session: Session) -> float:
        """Calculate strategic value score normalized to 0-10 scale"""
        MAX_POSSIBLE_POINTS = 2.0  # Gap Fill(1.0) + Trending(0.5) + Unique(0.5)
        
        raw_score = 0.0
        
        # Knowledge Gap Filling (Max 1.0 points)
        if self._is_category_underrepresented(post.creator.category, session):
            raw_score += 1.0
        elif self._get_category_transcription_count(post.creator.category, session) < 10:
            raw_score += 0.5  # Still building knowledge in this category
        
        # Trending Topic Alignment (Max 0.5 points)
        if self._contains_trending_keywords(post.caption or ""):
            raw_score += 0.5
        
        # Unique Technique/Pattern Detection (Max 0.5 points)
        if self._contains_unique_pattern(post):
            raw_score += 0.5
        
        # Normalize to 0-10 scale
        strategic_score_10 = (raw_score / MAX_POSSIBLE_POINTS) * 10
        return min(strategic_score_10, 10.0)
    
    def _calculate_urgency_score(self, post: Post) -> float:
        """Calculate time sensitivity score on 0-10 scale"""
        if not post.scraped_at:
            return 5.0  # Default for unknown date
            
        days_old = (datetime.now() - post.scraped_at).days
        
        if days_old <= 2:       score = 10.0  # Very recent - capture trends
        elif days_old <= 7:     score = 8.0   # Recent - still relevant
        elif days_old <= 14:    score = 6.0   # Somewhat recent
        elif days_old <= 30:    score = 4.0   # Getting older
        elif days_old <= 60:    score = 2.0   # Old content
        else:                   score = 1.0   # Very old
        
        return score
    
    # Helper methods for strategic scoring
    def _is_category_underrepresented(self, category: str, session: Session) -> bool:
        """Check if we need more transcriptions from this category"""
        return self._get_category_transcription_count(category, session) < 5
    
    def _get_category_transcription_count(self, category: str, session: Session) -> int:
        """Get count of completed transcriptions for this category"""
        count = (session.query(TranscriptionJob)
                .join(Post)
                .join(Creator)
                .filter(Creator.category == category)
                .filter(TranscriptionJob.status == 'completed')
                .count())
        return count
    
    def _contains_trending_keywords(self, text: str) -> bool:
        """Check if text contains trending keywords"""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in self.trending_keywords)
    
    def _contains_unique_pattern(self, post: Post) -> bool:
        """Detect if post contains unique/rare techniques (simplified heuristic)"""
        # Simple heuristics for unique patterns
        caption = (post.caption or "").lower()
        
        # Look for framework mentions
        frameworks = ["framework", "method", "system", "process", "strategy", "technique"]
        if any(fw in caption for fw in frameworks):
            return True
            
        # Look for numbered lists/steps
        if re.search(r'\b(?:[1-9]\.|step [1-9])', caption):
            return True
            
        return False
    
    def _estimate_transcription_cost(self, post: Post) -> float:
        """Estimate Whisper API cost for this video"""
        
        # Estimate video duration (rough guess from content type)
        estimated_minutes = 1.5  # Most IG posts are 30-90 seconds
        
        # Instagram Reels are typically shorter
        if hasattr(post, 'post_type'):
            if post.post_type == "reel":
                estimated_minutes = 0.75
            elif post.post_type == "video":
                estimated_minutes = 2.0
            
        return estimated_minutes * self.whisper_cost_per_minute
    
    def get_transcription_candidates(self, session: Session, limit: int = 20) -> List[Dict[str, Any]]:
        """Get prioritized list of posts worth transcribing using v2.0 scoring"""
        
        candidates = []
        
        # Get all video posts not yet transcribed
        video_posts = (session.query(Post)
                      .join(Creator)  # Ensure creator relationship
                      .filter(Post.video_url.isnot(None))
                      .filter(~Post.id.in_(
                          session.query(TranscriptionJob.post_id)
                          .filter(TranscriptionJob.status.in_(['completed', 'processing']))
                      ))
                      .order_by(desc(Post.views))
                      .limit(100)  # Check top 100 by views
                      .all())
        
        logger.info(f"🔍 Analyzing {len(video_posts)} video posts for transcription candidates")
        
        for post in video_posts:
            # Use new scoring system
            analysis = self.calculate_priority_score(post, session)
            
            if analysis["transcribe"]:
                candidates.append({
                    "post": {
                        "id": post.id,
                        "post_id": post.post_id,
                        "url": post.url,
                        "views": post.views,
                        "engagement_rate": post.engagement_rate,
                        "caption": (post.caption or "")[:100] + "..." if post.caption else ""
                    },
                    "creator_username": post.creator.username,
                    "creator_category": post.creator.category,
                    "priority_score": analysis["priority_score"],
                    "component_scores": analysis["component_scores"],
                    "estimated_cost": analysis["estimated_cost"],
                    "roi_score": analysis["roi_score"],
                    "views": post.views,
                    "engagement_rate": post.engagement_rate,
                    "post_caption": (post.caption or "")[:100] + "..." if post.caption else ""
                })
        
        # Sort by ROI score (highest ROI first for budget optimization)
        candidates.sort(key=lambda x: x["roi_score"], reverse=True)
        
        logger.info(f"📊 Found {len(candidates)} high-priority candidates")
        return candidates[:limit]
    
    def create_transcription_jobs(self, session: Session, post_ids: List[int]) -> Dict[str, Any]:
        """Create transcription jobs for selected posts with v2.0 priority scoring"""
        
        created_jobs = []
        total_estimated_cost = 0.0
        job_details = []
        
        for post_id in post_ids:
            post = session.query(Post).filter_by(id=post_id).first()
            if not post:
                continue
                
            # Calculate priority using new system
            analysis = self.calculate_priority_score(post, session)
            
            # Create transcription job with calculated priority
            job = TranscriptionJob(
                post_id=post_id,
                status='queued',
                priority=int(analysis["priority_score"]),  # Convert to int (1-10)
                audio_url=post.video_url
            )
            
            session.add(job)
            created_jobs.append(job)
            cost = analysis["estimated_cost"]
            total_estimated_cost += cost
            
            job_details.append({
                "job_id": job.id,
                "post_id": post_id,
                "creator": post.creator.username,
                "priority_score": analysis["priority_score"],
                "roi_score": analysis["roi_score"], 
                "estimated_cost": cost
            })
        
        session.commit()
        
        logger.info(f"📝 Created {len(created_jobs)} transcription jobs")
        logger.info(f"💰 Total estimated cost: ${total_estimated_cost:.3f}")
        
        return {
            "jobs_created": len(created_jobs),
            "estimated_cost": round(total_estimated_cost, 3),
            "job_ids": [job.id for job in created_jobs],
            "job_details": job_details
        }
    
    def get_budget_optimized_selection(self, session: Session, monthly_budget: float = None) -> Dict[str, Any]:
        """Get optimal selection of posts to transcribe within budget constraints"""
        
        budget = monthly_budget or self.max_monthly_budget
        candidates = self.get_transcription_candidates(session, limit=50)
        
        # Greedy selection based on ROI (highest ROI first until budget exhausted)
        selected = []
        total_cost = 0.0
        total_roi = 0.0
        
        for candidate in candidates:
            cost = candidate["estimated_cost"]
            if total_cost + cost <= budget:
                selected.append(candidate)
                total_cost += cost
                total_roi += candidate["roi_score"]
            else:
                break
        
        return {
            "selected_posts": selected,
            "total_cost": round(total_cost, 3),
            "total_roi": round(total_roi, 1),
            "budget_used": round((total_cost / budget) * 100, 1),
            "remaining_budget": round(budget - total_cost, 3),
            "avg_priority_score": round(sum(p["priority_score"] for p in selected) / len(selected), 2) if selected else 0
        }
    
    def get_monthly_usage_stats(self, session: Session) -> Dict[str, Any]:
        """Get current month's transcription usage and costs"""
        
        # Get current month's completed jobs
        current_month_start = datetime.now().replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        
        monthly_jobs = (session.query(TranscriptionJob)
                       .filter(TranscriptionJob.completed_at >= current_month_start)
                       .filter(TranscriptionJob.status == 'completed')
                       .all())
        
        total_spent = 0.0
        for job in monthly_jobs:
            # Estimate cost based on processing time or default
            if job.processing_time_seconds:
                estimated_minutes = job.processing_time_seconds / 60
            else:
                estimated_minutes = 1.5  # Default estimate
            total_spent += estimated_minutes * self.whisper_cost_per_minute
        
        return {
            "jobs_completed_this_month": len(monthly_jobs),
            "estimated_spent": round(total_spent, 3),
            "budget_remaining": round(self.max_monthly_budget - total_spent, 3),
            "budget_used_percent": round((total_spent / self.max_monthly_budget) * 100, 1),
            "days_remaining_in_month": (datetime.now().replace(month=datetime.now().month+1, day=1) - datetime.now()).days
        }

# Usage functions for Web UI integration
def suggest_transcriptions_for_ui(session: Session, budget: float = 50.0) -> Dict[str, Any]:
    """Get comprehensive transcription suggestions for the web UI"""
    
    manager = SmartTranscriptionManager()
    
    # Get candidates and budget optimization
    candidates = manager.get_transcription_candidates(session, limit=20)
    budget_selection = manager.get_budget_optimized_selection(session, budget)
    monthly_stats = manager.get_monthly_usage_stats(session)
    
    # Categorize by priority for UI display
    high_priority = [c for c in candidates if c["priority_score"] >= 8.0]
    medium_priority = [c for c in candidates if 6.0 <= c["priority_score"] < 8.0]
    
    return {
        "candidates": {
            "all": candidates[:15],  # Limit for UI display
            "high_priority": high_priority,
            "medium_priority": medium_priority
        },
        "budget_optimization": budget_selection,
        "monthly_stats": monthly_stats,
        "recommendations": {
            "optimal_batch": len(budget_selection["selected_posts"]),
            "focus_message": f"Focus on {len(high_priority)} high-priority posts (8.0+ score) for maximum ROI",
            "budget_status": "healthy" if monthly_stats["budget_used_percent"] < 70 else "monitor"
        }
    }

def get_post_analysis(session: Session, post_id: int) -> Dict[str, Any]:
    """Get detailed analysis for a specific post"""
    
    manager = SmartTranscriptionManager()
    post = session.query(Post).filter_by(id=post_id).first()
    
    if not post:
        return {"error": "Post not found"}
    
    analysis = manager.calculate_priority_score(post, session)
    
    return {
        "post_id": post_id,
        "creator": post.creator.username,
        "analysis": analysis,
        "post_metrics": {
            "views": post.views,
            "engagement_rate": post.engagement_rate,
            "caption_preview": (post.caption or "")[:200] + "..." if post.caption else ""
        }
    }