"""
Advanced Content Generation Pipeline with Multi-Specialist Framework
"""

import logging
import json
import random
from datetime import datetime
from typing import List, Dict, Any, Optional, Tuple
from sqlalchemy.orm import Session
from database.models import Creator, Post, ContentAnalysis, ScriptGeneration
from agents.specialist_analyzers import run_all_specialist_analyses
import openai
import config

logger = logging.getLogger(__name__)

class ContentGenerationPipeline:
    """
    Advanced content generation pipeline that leverages insights from all specialist analyzers
    to create highly targeted, personalized content
    """
    
    def __init__(self):
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        self.story_frameworks = {
            "problem_solution": {
                "structure": ["Hook/Problem", "Agitation", "Solution", "Proof/Results", "Call to Action"],
                "effectiveness": 0.85
            },
            "before_after": {
                "structure": ["Before State", "Transformation", "After State", "How Others Can Do It", "CTA"],
                "effectiveness": 0.80
            },
            "tutorial": {
                "structure": ["What We're Building", "Why It Matters", "Step-by-Step", "Results", "Next Steps"],
                "effectiveness": 0.75
            },
            "personal_story": {
                "structure": ["Setting the Scene", "Challenge/Conflict", "Discovery/Realization", "Outcome", "Lesson/CTA"],
                "effectiveness": 0.88
            },
            "trend_analysis": {
                "structure": ["Trending Topic", "Why It's Important", "Analysis/Insights", "Predictions", "Action Items"],
                "effectiveness": 0.82
            }
        }
    
    def get_trending_topics(self, session: Session, category: str = "ai_builder") -> List[Dict[str, Any]]:
        """Get trending topics from specialist analysis"""
        from agents.specialist_analyzers import AIBuilderAnalyzer
        
        analyzer = AIBuilderAnalyzer()
        results = analyzer.analyze_trending_topics(session, days_back=30)
        
        return results.get('trending_topics', [])
    
    def get_viral_patterns(self, session: Session, category: str = "ai_builder") -> List[Dict[str, Any]]:
        """Get viral patterns from specialist analysis"""
        from agents.specialist_analyzers import AIBuilderAnalyzer
        
        analyzer = AIBuilderAnalyzer()
        results = analyzer.analyze_viral_ai_patterns(session)
        
        return results.get('viral_hooks', [])
    
    def get_cross_category_insights(self, session: Session) -> Dict[str, Any]:
        """Get cross-category insights for technique combinations"""
        from agents.specialist_analyzers import CrossCategoryAnalyzer
        
        analyzer = CrossCategoryAnalyzer()
        return analyzer.analyze_cross_pollination(session)
    
    def select_optimal_topic_and_framework(self, session: Session, user_preferences: Dict[str, Any]) -> Dict[str, Any]:
        """
        Select the best topic and story framework based on:
        1. Trending topics from AI builders
        2. User's content goals
        3. Cross-category insights
        4. Viral patterns
        """
        logger.info("🎯 Selecting optimal topic and framework...")
        
        # Get trending topics
        trending_topics = self.get_trending_topics(session)
        viral_patterns = self.get_viral_patterns(session)
        cross_insights = self.get_cross_category_insights(session)
        
        # User preferences
        target_category = user_preferences.get('target_category', 'ai_builder')
        content_goal = user_preferences.get('content_goal', 'educational')  # educational, promotional, storytelling
        audience_level = user_preferences.get('audience_level', 'intermediate')  # beginner, intermediate, expert
        
        # Topic selection logic
        if trending_topics:
            # Prefer topics with highest trend score and views
            selected_topic = trending_topics[0]
        else:
            selected_topic = {"topic": "AI automation", "trend_score": 0.7, "avg_views": 25000}
        
        # Framework selection based on content goal and cross-category insights
        framework_priority = {
            "educational": ["tutorial", "problem_solution", "trend_analysis"],
            "promotional": ["before_after", "personal_story", "problem_solution"],
            "storytelling": ["personal_story", "before_after", "trend_analysis"]
        }
        
        preferred_frameworks = framework_priority.get(content_goal, ["problem_solution"])
        selected_framework = preferred_frameworks[0]  # Take highest priority
        
        # Get viral hooks for the content
        selected_hooks = viral_patterns[:3] if viral_patterns else []
        
        # Cross-category enhancement recommendations
        enhancement_suggestions = []
        if cross_insights.get('recommendations'):
            for rec in cross_insights['recommendations']:
                if rec.get('for_category') == target_category:
                    enhancement_suggestions.append(rec)
        
        return {
            "selected_topic": selected_topic,
            "story_framework": {
                "name": selected_framework,
                **self.story_frameworks[selected_framework]
            },
            "viral_hooks": selected_hooks,
            "enhancement_suggestions": enhancement_suggestions,
            "personalization": {
                "target_category": target_category,
                "content_goal": content_goal,
                "audience_level": audience_level
            }
        }
    
    def generate_content_script(self, session: Session, content_strategy: Dict[str, Any], user_prompt: str) -> Dict[str, Any]:
        """Generate the actual content script using GPT-4 with all insights"""
        logger.info("✍️ Generating content script with AI...")
        
        topic = content_strategy['selected_topic']
        framework = content_strategy['story_framework']
        hooks = content_strategy['viral_hooks']
        enhancements = content_strategy['enhancement_suggestions']
        personalization = content_strategy['personalization']
        
        # Build comprehensive prompt
        prompt = f"""
        Create a highly engaging social media script based on this multi-specialist analysis:

        USER REQUEST: {user_prompt}

        TRENDING TOPIC: {topic['topic']} (Trend Score: {topic.get('trend_score', 0)})
        
        STORY FRAMEWORK: {framework['name']}
        Structure to follow: {' → '.join(framework['structure'])}
        
        VIRAL HOOKS TO INCORPORATE:
        {json.dumps(hooks[:2], indent=2) if hooks else "Use curiosity gaps and problem-solving hooks"}
        
        CROSS-CATEGORY ENHANCEMENTS:
        {json.dumps(enhancements, indent=2) if enhancements else "Use educational + storytelling combination"}
        
        PERSONALIZATION:
        - Target Category: {personalization['target_category']}
        - Content Goal: {personalization['content_goal']}
        - Audience Level: {personalization['audience_level']}
        
        REQUIREMENTS:
        1. Follow the story structure exactly
        2. Incorporate at least 2 viral hooks naturally
        3. Include trending topic authentically
        4. Add cross-category techniques for engagement boost
        5. Match the audience level and content goal
        6. Include a clear, actionable CTA
        7. Use emojis strategically
        8. Keep it authentic and valuable
        
        ADDITIONAL GUIDELINES:
        - For AI Builder content: Focus on practical tools and automation
        - For Educational content: Include step-by-step instructions
        - For Storytelling: Use personal experiences and relatable scenarios
        - For Promotional: Show clear before/after transformation
        
        Generate a script that would achieve high engagement based on these viral patterns.
        
        Respond in this JSON format:
        {{
            "script": "The complete social media script...",
            "hook_line": "The opening hook sentence",
            "key_points": ["Point 1", "Point 2", "Point 3"],
            "call_to_action": "The specific CTA",
            "hashtags": ["#hashtag1", "#hashtag2"],
            "estimated_performance": {{
                "engagement_rate_prediction": 0.08,
                "viral_potential": 0.7,
                "target_audience_match": 0.9
            }},
            "techniques_used": ["technique1", "technique2"],
            "why_it_works": "Explanation of why this script should perform well"
        }}
        """
        
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7
            )
            
            result = json.loads(response.choices[0].message.content)
            
            # Store the generation in database
            generation = ScriptGeneration(
                user_prompt=user_prompt,
                target_niche=personalization['target_category'],
                desired_style=framework['name'],
                patterns_used=json.dumps([h.get('hook', '') for h in hooks]),
                confidence_score=result['estimated_performance'].get('viral_potential', 0.5),
                generated_script=result['script'],
                hook_used=result['hook_line'],
                psychological_triggers_used=json.dumps(result.get('techniques_used', [])),
                estimated_performance=result['estimated_performance'].get('engagement_rate_prediction', 0.05)
            )
            
            session.add(generation)
            session.commit()
            
            logger.info(f"✅ Content script generated and saved to database")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Content generation failed: {str(e)}")
            return {"error": str(e)}
    
    def create_content_variations(self, session: Session, base_script: Dict[str, Any], num_variations: int = 3) -> List[Dict[str, Any]]:
        """Create variations of the base script for A/B testing"""
        logger.info(f"🔄 Creating {num_variations} content variations...")
        
        variations = []
        
        variation_prompts = [
            "Make this more conversational and personal",
            "Make this more educational and tutorial-focused", 
            "Make this more urgent and action-oriented"
        ]
        
        for i, variation_style in enumerate(variation_prompts[:num_variations]):
            prompt = f"""
            Take this successful script and create a variation with this style: {variation_style}
            
            ORIGINAL SCRIPT: {base_script.get('script', '')}
            
            Keep the same core message and CTA, but adjust the:
            - Tone and voice
            - Opening hook
            - Supporting details
            - Emotional appeal
            
            Return the same JSON format as before.
            """
            
            try:
                response = self.client.chat.completions.create(
                    model="gpt-4",
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.8
                )
                
                variation = json.loads(response.choices[0].message.content)
                variation['variation_type'] = variation_style
                variations.append(variation)
                
            except Exception as e:
                logger.error(f"❌ Variation {i+1} failed: {str(e)}")
        
        return variations
    
    def generate_complete_content_package(self, session: Session, user_prompt: str, user_preferences: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Complete end-to-end content generation pipeline
        """
        logger.info("🚀 Starting complete content generation pipeline...")
        
        if user_preferences is None:
            user_preferences = {
                'target_category': 'ai_builder',
                'content_goal': 'educational',
                'audience_level': 'intermediate'
            }
        
        try:
            # Step 1: Analyze and select strategy
            content_strategy = self.select_optimal_topic_and_framework(session, user_preferences)
            logger.info(f"📋 Selected topic: {content_strategy['selected_topic']['topic']}")
            logger.info(f"📖 Selected framework: {content_strategy['story_framework']['name']}")
            
            # Step 2: Generate main script
            main_script = self.generate_content_script(session, content_strategy, user_prompt)
            
            if 'error' in main_script:
                return main_script
            
            # Step 3: Create variations for A/B testing
            variations = self.create_content_variations(session, main_script, num_variations=2)
            
            # Step 4: Compile complete package
            content_package = {
                "user_prompt": user_prompt,
                "content_strategy": content_strategy,
                "main_script": main_script,
                "variations": variations,
                "performance_predictions": {
                    "estimated_engagement": main_script['estimated_performance']['engagement_rate_prediction'],
                    "viral_potential": main_script['estimated_performance']['viral_potential'],
                    "best_posting_time": "Based on AI builder patterns: 9-11 AM or 2-4 PM EST",
                    "optimal_hashtags": main_script.get('hashtags', [])
                },
                "optimization_tips": [
                    "Test all variations to find highest performing version",
                    "Post during peak engagement times for your audience",
                    "Monitor comments for additional content ideas",
                    "Follow up with related content within 24-48 hours"
                ],
                "generated_at": datetime.now().isoformat()
            }
            
            logger.info("🎉 Complete content package generated successfully!")
            return content_package
            
        except Exception as e:
            logger.error(f"❌ Content generation pipeline failed: {str(e)}")
            return {"error": str(e)}

# Convenience functions for different content types
def generate_ai_trend_content(session: Session, user_idea: str) -> Dict[str, Any]:
    """Generate content focused on AI trends"""
    generator = ContentGenerationPipeline()
    preferences = {
        'target_category': 'ai_builder',
        'content_goal': 'educational',
        'audience_level': 'intermediate'
    }
    return generator.generate_complete_content_package(session, user_idea, preferences)

def generate_story_driven_content(session: Session, user_idea: str) -> Dict[str, Any]:
    """Generate content using storytelling approaches"""
    generator = ContentGenerationPipeline()
    preferences = {
        'target_category': 'storyteller',
        'content_goal': 'storytelling',
        'audience_level': 'beginner'
    }
    return generator.generate_complete_content_package(session, user_idea, preferences)

def generate_growth_focused_content(session: Session, user_idea: str) -> Dict[str, Any]:
    """Generate content focused on marketing/growth"""
    generator = ContentGenerationPipeline()
    preferences = {
        'target_category': 'marketer',
        'content_goal': 'promotional',
        'audience_level': 'intermediate'
    }
    return generator.generate_complete_content_package(session, user_idea, preferences)