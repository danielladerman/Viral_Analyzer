"""
Specialized analyzers for each creator category in the Multi-Specialist Framework
"""

import logging
import json
import re
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from database.models import Creator, Post, ContentAnalysis, Pattern
import openai
import config

logger = logging.getLogger(__name__)

class AIBuilderAnalyzer:
    """Specialized analyzer for AI Builder creators - focuses on tech trends and tool analysis"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.category = "ai_builder"
    
    def analyze_trending_topics(self, session: Session, days_back: int = 30) -> Dict[str, Any]:
        """Identify trending AI topics from AI builder posts"""
        logger.info(f"🤖 Analyzing AI trending topics from last {days_back} days...")
        
        # Get AI builder posts from recent period
        cutoff_date = datetime.now() - timedelta(days=days_back)
        ai_posts = (session.query(Post)
                   .join(Creator)
                   .filter(Creator.category == self.category)
                   .filter(Post.scraped_at >= cutoff_date)
                   .order_by(desc(Post.views))
                   .limit(50)
                   .all())
        
        if not ai_posts:
            return {"error": "No AI builder posts found in specified timeframe"}
        
        # Extract trending topics using GPT-4
        captions_text = "\n---\n".join([
            f"Post {i+1} ({post.views} views): {post.caption or 'No caption'}"
            for i, post in enumerate(ai_posts[:20])
        ])
        
        prompt = f"""
        Analyze these recent high-performing AI builder posts to identify trending topics and emerging tools:

        {captions_text}

        Please identify:
        1. Top 5 trending AI topics/tools mentioned
        2. Emerging technologies gaining momentum 
        3. Common pain points being addressed
        4. Hot keywords and terminology
        5. Tool categories getting most attention

        Respond in JSON format:
        {{
            "trending_topics": [
                {{"topic": "Topic Name", "mentions": 5, "avg_views": 12000, "trend_score": 0.9}}
            ],
            "emerging_technologies": ["tech1", "tech2"],
            "pain_points": ["problem1", "problem2"], 
            "hot_keywords": ["keyword1", "keyword2"],
            "tool_categories": [
                {{"category": "AI Voice", "popularity": 0.8, "posts": 3}}
            ],
            "insights": ["Key insight 1", "Key insight 2"]
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.3
            )
            
            analysis = json.loads(response.choices[0].message.content)
            analysis['analyzed_posts'] = len(ai_posts)
            analysis['time_period'] = f"{days_back} days"
            analysis['category'] = self.category
            
            return analysis
            
        except Exception as e:
            logger.error(f"❌ AI Builder trend analysis failed: {str(e)}")
            return {"error": str(e)}
    
    def analyze_viral_ai_patterns(self, session: Session) -> Dict[str, Any]:
        """Identify patterns that make AI content go viral"""
        logger.info("🔥 Analyzing viral AI content patterns...")
        
        # Get viral AI builder posts
        viral_ai_posts = (session.query(Post)
                         .join(Creator)
                         .filter(Creator.category == self.category)
                         .filter(Post.is_viral == True)
                         .order_by(desc(Post.viral_score))
                         .limit(20)
                         .all())
        
        if not viral_ai_posts:
            return {"error": "No viral AI builder posts found"}
        
        # Analyze viral patterns
        viral_content = "\n---\n".join([
            f"VIRAL POST {i+1} ({post.engagement_rate*100:.1f}% engagement, {post.views} views):\n{post.caption or 'No caption'}"
            for i, post in enumerate(viral_ai_posts)
        ])
        
        prompt = f"""
        Analyze these viral AI builder posts to identify what makes AI content go viral:

        {viral_content}

        Identify:
        1. Common viral hooks used in AI content
        2. Most effective post structures 
        3. Psychological triggers that work for tech audience
        4. Timing patterns (product launches, trend reactions, etc.)
        5. Content formats that perform best
        6. Language patterns and terminology that engage

        Respond in JSON format:
        {{
            "viral_hooks": [
                {{"hook": "Hook text", "usage_count": 3, "avg_engagement": 0.15}}
            ],
            "post_structures": [
                {{"structure": "Problem → Solution → Demo", "effectiveness": 0.9}}
            ],
            "psychological_triggers": ["curiosity_gap", "fomo", "social_proof"],
            "timing_patterns": ["New AI tool launch", "Breaking AI news reaction"],
            "best_formats": [
                {{"format": "Video demo", "viral_rate": 0.3}}
            ],
            "language_patterns": ["Must-use phrases", "Technical terms that engage"],
            "success_formula": "Step-by-step formula for viral AI content"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )
            
            return json.loads(response.choices[0].message.content)
            
        except Exception as e:
            logger.error(f"❌ Viral AI pattern analysis failed: {str(e)}")
            return {"error": str(e)}

class StorytellerAnalyzer:
    """Specialized analyzer for Storyteller creators - focuses on narrative patterns and hooks"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.category = "storyteller"
    
    def analyze_narrative_hooks(self, session: Session) -> Dict[str, Any]:
        """Identify most effective storytelling hooks and opening patterns"""
        logger.info("📖 Analyzing storytelling hooks and narrative patterns...")
        
        # Get top storyteller posts
        storyteller_posts = (session.query(Post)
                           .join(Creator)
                           .filter(Creator.category == self.category)
                           .order_by(desc(Post.engagement_rate))
                           .limit(30)
                           .all())
        
        if not storyteller_posts:
            return {"error": "No storyteller posts found"}
        
        # Extract opening lines and story structures
        story_content = "\n---\n".join([
            f"POST {i+1} (Engagement: {post.engagement_rate*100:.1f}%):\n{post.caption[:300] if post.caption else 'No caption'}..."
            for i, post in enumerate(storyteller_posts)
        ])
        
        prompt = f"""
        Analyze these high-engagement storytelling posts to identify narrative patterns:

        {story_content}

        Identify:
        1. Most effective opening hooks (first 1-2 sentences)
        2. Story structures that engage (problem-solution, journey, transformation, etc.)
        3. Emotional triggers used in storytelling
        4. Pacing and rhythm patterns
        5. Character development techniques
        6. Conflict and resolution patterns
        7. Call-to-action strategies in stories

        Respond in JSON format:
        {{
            "opening_hooks": [
                {{"hook_pattern": "Pattern description", "examples": ["Example 1"], "effectiveness": 0.8}}
            ],
            "story_structures": [
                {{"structure": "Structure name", "pattern": "Beginning → Middle → End description", "usage_rate": 0.6}}
            ],
            "emotional_triggers": ["trigger1", "trigger2"],
            "pacing_techniques": ["Fast opening", "Slow build"],
            "character_techniques": ["Relatable protagonist", "Vulnerability"],
            "conflict_patterns": ["Internal struggle", "External obstacle"],
            "cta_strategies": ["Question ending", "Cliffhanger"]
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
            logger.error(f"❌ Storyteller analysis failed: {str(e)}")
            return {"error": str(e)}

class MarketerAnalyzer:
    """Specialized analyzer for Marketer creators - focuses on growth tactics and persuasion"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.category = "marketer"
    
    def analyze_growth_tactics(self, session: Session) -> Dict[str, Any]:
        """Identify growth tactics and persuasion techniques used by marketers"""
        logger.info("📈 Analyzing marketing growth tactics and persuasion patterns...")
        
        # Get marketer posts
        marketer_posts = (session.query(Post)
                         .join(Creator)
                         .filter(Creator.category == self.category)
                         .order_by(desc(Post.engagement_rate))
                         .limit(30)
                         .all())
        
        if not marketer_posts:
            return {"error": "No marketer posts found"}
        
        marketing_content = "\n---\n".join([
            f"POST {i+1} (Engagement: {post.engagement_rate*100:.1f}%, {post.views} views):\n{post.caption or 'No caption'}"
            for i, post in enumerate(marketer_posts)
        ])
        
        prompt = f"""
        Analyze these marketing posts to identify growth tactics and persuasion techniques:

        {marketing_content}

        Identify:
        1. Lead generation tactics used
        2. Persuasion frameworks (AIDA, PAS, etc.)
        3. Social proof strategies
        4. Call-to-action patterns that convert
        5. Audience engagement techniques
        6. Authority building methods
        7. Scarcity and urgency tactics
        8. Value proposition presentations

        Respond in JSON format:
        {{
            "lead_generation": [
                {{"tactic": "Tactic name", "description": "How it works", "effectiveness": 0.8}}
            ],
            "persuasion_frameworks": [
                {{"framework": "AIDA", "usage_examples": ["Example"], "conversion_rate": 0.7}}
            ],
            "social_proof": ["Testimonials", "Numbers", "Case studies"],
            "cta_patterns": [
                {{"pattern": "CTA type", "conversion_rate": 0.6, "examples": ["Example"]}}
            ],
            "engagement_techniques": ["Question hooks", "Controversy"],
            "authority_building": ["Credentials", "Results", "Experience"],
            "urgency_tactics": ["Limited time", "Scarcity"],
            "value_propositions": ["Clear benefit statements"]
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
            logger.error(f"❌ Marketer analysis failed: {str(e)}")
            return {"error": str(e)}

class EducatorAnalyzer:
    """Specialized analyzer for Educator creators - focuses on teaching methods"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.category = "educator"
    
    def analyze_teaching_methods(self, session: Session) -> Dict[str, Any]:
        """Identify effective teaching and explanation techniques"""
        logger.info("🎓 Analyzing educational content and teaching methods...")
        
        # Get educator posts
        educator_posts = (session.query(Post)
                         .join(Creator)
                         .filter(Creator.category == self.category)
                         .order_by(desc(Post.engagement_rate))
                         .limit(30)
                         .all())
        
        if not educator_posts:
            return {"error": "No educator posts found"}
        
        educational_content = "\n---\n".join([
            f"POST {i+1} (Engagement: {post.engagement_rate*100:.1f}%):\n{post.caption or 'No caption'}"
            for i, post in enumerate(educator_posts)
        ])
        
        prompt = f"""
        Analyze these educational posts to identify effective teaching methods:

        {educational_content}

        Identify:
        1. Content structuring methods (step-by-step, examples-first, etc.)
        2. Complex concept simplification techniques  
        3. Engagement maintenance strategies
        4. Knowledge retention methods
        5. Interactive elements and questions
        6. Visual explanation patterns
        7. Real-world application examples
        8. Progressive learning approaches

        Respond in JSON format:
        {{
            "content_structures": [
                {{"structure": "Step-by-step", "effectiveness": 0.9, "use_cases": ["Tutorials"]}}
            ],
            "simplification_techniques": ["Analogies", "Visual metaphors", "Real examples"],
            "engagement_strategies": ["Questions", "Polls", "Challenges"],
            "retention_methods": ["Repetition", "Summaries", "Action items"],
            "interactive_elements": ["Ask questions", "Fill in blanks"],
            "visual_patterns": ["Diagrams", "Screenshots", "Demonstrations"],
            "application_examples": ["Real case studies", "Practical exercises"],
            "learning_progressions": ["Beginner → Intermediate → Advanced"]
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
            logger.error(f"❌ Educator analysis failed: {str(e)}")
            return {"error": str(e)}

class CrossCategoryAnalyzer:
    """Analyze patterns when different specialist categories combine techniques"""
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
    
    def analyze_cross_pollination(self, session: Session) -> Dict[str, Any]:
        """Identify when creators successfully use techniques from other categories"""
        logger.info("🔄 Analyzing cross-category technique usage...")
        
        # Get top posts from all categories
        all_posts = (session.query(Post)
                    .join(Creator)
                    .filter(Creator.category.isnot(None))
                    .order_by(desc(Post.engagement_rate))
                    .limit(50)
                    .all())
        
        if not all_posts:
            return {"error": "No categorized posts found"}
        
        # Group by category for analysis
        posts_by_category = {}
        for post in all_posts:
            category = post.creator.category
            if category not in posts_by_category:
                posts_by_category[category] = []
            posts_by_category[category].append(post)
        
        cross_analysis_content = ""
        for category, posts in posts_by_category.items():
            cross_analysis_content += f"\n=== {category.upper()} POSTS ===\n"
            for i, post in enumerate(posts[:5]):
                cross_analysis_content += f"{category} Post {i+1} ({post.engagement_rate*100:.1f}% engagement): {post.caption[:200] if post.caption else 'No caption'}...\n"
        
        prompt = f"""
        Analyze these posts from different creator categories to identify cross-pollination patterns:

        {cross_analysis_content}

        Look for:
        1. AI builders using storytelling techniques
        2. Storytellers discussing AI/tech topics  
        3. Marketers using educational approaches
        4. Educators using marketing tactics
        5. Personal brands incorporating other category techniques

        Identify successful combinations and their effectiveness.

        Respond in JSON format:
        {{
            "cross_pollination_patterns": [
                {{
                    "combination": "AI Builder + Storytelling",
                    "description": "How they combine techniques",
                    "effectiveness_boost": 0.3,
                    "examples": ["Specific example"],
                    "success_factors": ["Why it works"]
                }}
            ],
            "most_effective_combinations": ["Combo 1", "Combo 2"],
            "emerging_hybrid_styles": ["New style emerging"],
            "recommendations": [
                {{
                    "for_category": "ai_builder",
                    "should_adopt": "storytelling hooks",
                    "expected_impact": "25% engagement boost"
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
            logger.error(f"❌ Cross-category analysis failed: {str(e)}")
            return {"error": str(e)}

def run_all_specialist_analyses(session: Session) -> Dict[str, Any]:
    """Run all specialist analyses and return comprehensive results"""
    logger.info("🚀 Starting comprehensive specialist analysis...")
    
    results = {
        "timestamp": datetime.now().isoformat(),
        "analyses": {}
    }
    
    # Run AI Builder analysis
    ai_analyzer = AIBuilderAnalyzer()
    results["analyses"]["ai_builder"] = {
        "trending_topics": ai_analyzer.analyze_trending_topics(session),
        "viral_patterns": ai_analyzer.analyze_viral_ai_patterns(session)
    }
    
    # Run Storyteller analysis  
    story_analyzer = StorytellerAnalyzer()
    results["analyses"]["storyteller"] = {
        "narrative_hooks": story_analyzer.analyze_narrative_hooks(session)
    }
    
    # Run Marketer analysis
    marketer_analyzer = MarketerAnalyzer()
    results["analyses"]["marketer"] = {
        "growth_tactics": marketer_analyzer.analyze_growth_tactics(session)
    }
    
    # Run Educator analysis
    educator_analyzer = EducatorAnalyzer()
    results["analyses"]["educator"] = {
        "teaching_methods": educator_analyzer.analyze_teaching_methods(session)
    }
    
    # Run cross-category analysis
    cross_analyzer = CrossCategoryAnalyzer()
    results["analyses"]["cross_category"] = {
        "cross_pollination": cross_analyzer.analyze_cross_pollination(session)
    }
    
    logger.info("✅ All specialist analyses completed!")
    return results