"""
Agent 3: Pattern Analysis Agent
Analyzes viral content patterns using GPT-4 and statistical analysis
"""

import logging
import pandas as pd
import json
import re
from typing import Dict, List, Tuple, Any
import openai
from collections import Counter
import config

class PatternAnalyzer:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
    def extract_hooks(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Extract and categorize hooks from transcripts
        """
        self.logger.info("🎣 Extracting hooks from transcripts")
        
        hooks = []
        hook_types = []
        
        for idx, row in df.iterrows():
            transcript = row.get('transcript', '')
            if not transcript:
                hooks.append('')
                hook_types.append('unknown')
                continue
                
            # Extract first 20 words as potential hook
            words = transcript.split()
            hook = ' '.join(words[:20]) + ('...' if len(words) > 20 else '')
            hooks.append(hook)
            
            # Classify hook type
            hook_type = self._classify_hook_type(hook)
            hook_types.append(hook_type)
        
        df_copy = df.copy()
        df_copy['hook'] = hooks
        df_copy['hook_type'] = hook_types
        
        self.logger.info(f"✅ Extracted {len(hooks)} hooks")
        return df_copy
    
    def _classify_hook_type(self, hook: str) -> str:
        """
        Classify hook type based on content patterns
        """
        hook_lower = hook.lower()
        
        # Question hooks
        if any(starter in hook_lower for starter in ['did you know', 'have you ever', 'what if', 'why do', 'how to', 'can you']):
            return 'question'
        
        # Shock/surprise hooks
        if any(word in hook_lower for word in ['incredible', 'insane', 'crazy', 'mind-blowing', 'shocking', 'unbelievable']):
            return 'shock'
        
        # Story hooks
        if any(starter in hook_lower for starter in ['today i', 'yesterday i', 'last week', 'i just', 'so i was']):
            return 'story'
        
        # Controversy/disagreement hooks
        if any(word in hook_lower for word in ['most people', 'everyone thinks', 'wrong', 'mistake', 'don\'t know']):
            return 'controversy'
        
        # Direct benefit hooks
        if any(starter in hook_lower for starter in ['here\'s how', 'i\'ll show you', 'this will', 'you can']):
            return 'benefit'
        
        # Urgency hooks
        if any(word in hook_lower for word in ['now', 'today', 'immediately', 'right now', 'before']):
            return 'urgency'
        
        return 'other'
    
    def analyze_narrative_structure(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Analyze narrative structures using GPT-4
        """
        self.logger.info("📊 Analyzing narrative structures with GPT-4")
        
        # Select top performing posts for analysis
        top_posts = df.nlargest(10, 'engagement_rate')
        
        analysis_prompt = f"""
        Analyze these {len(top_posts)} high-performing social media transcripts for viral content patterns.
        
        For each transcript, identify:
        1. Hook strategy (first 3-5 seconds)
        2. Value delivery method
        3. Engagement techniques used
        4. Call-to-action approach
        5. Overall narrative structure
        
        Transcripts to analyze:
        """
        
        for idx, (_, post) in enumerate(top_posts.iterrows(), 1):
            analysis_prompt += f"\n\n--- Post {idx} (Engagement: {post['engagement_rate']:.3f}) ---\n"
            analysis_prompt += f"Caption: {post['caption'][:100]}...\n"
            analysis_prompt += f"Transcript: {post['transcript'][:500]}...\n"
        
        analysis_prompt += """
        
        Provide a comprehensive analysis focusing on:
        - Most effective hook patterns
        - Common narrative structures
        - Psychological triggers used
        - Timing and pacing patterns
        - What makes these posts viral
        
        Format as detailed analysis with specific examples and actionable insights.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL_GPT4,
                messages=[
                    {"role": "system", "content": "You are an expert content strategist analyzing viral social media patterns."},
                    {"role": "user", "content": analysis_prompt}
                ],
                temperature=0.3,
                max_tokens=2000
            )
            
            analysis = response.choices[0].message.content
            self.logger.info("✅ GPT-4 narrative analysis complete")
            return {"narrative_analysis": analysis}
            
        except Exception as e:
            self.logger.error(f"❌ GPT-4 analysis failed: {str(e)}")
            return {"narrative_analysis": "Analysis failed"}
    
    def extract_psychological_triggers(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Identify psychological triggers in viral content
        """
        self.logger.info("🧠 Extracting psychological triggers")
        
        triggers = {
            'scarcity': ['limited', 'only', 'exclusive', 'rare', 'few people'],
            'social_proof': ['everyone', 'most people', 'thousands', 'millions', 'popular'],
            'authority': ['expert', 'study shows', 'research', 'proven', 'scientists'],
            'curiosity_gap': ['secret', 'trick', 'what they don\'t', 'hidden', 'revealed'],
            'fear_of_missing_out': ['before it\'s', 'don\'t miss', 'last chance', 'hurry'],
            'reciprocity': ['free', 'give you', 'share', 'help you', 'for you']
        }
        
        trigger_counts = Counter()
        post_triggers = []
        
        for idx, row in df.iterrows():
            text = f"{row.get('caption', '')} {row.get('transcript', '')}".lower()
            post_trigger_list = []
            
            for trigger_type, keywords in triggers.items():
                if any(keyword in text for keyword in keywords):
                    trigger_counts[trigger_type] += 1
                    post_trigger_list.append(trigger_type)
            
            post_triggers.append(', '.join(post_trigger_list))
        
        df_copy = df.copy()
        df_copy['psychological_triggers'] = post_triggers
        
        trigger_analysis = {
            'trigger_frequency': dict(trigger_counts),
            'most_common_triggers': trigger_counts.most_common(3)
        }
        
        self.logger.info(f"✅ Identified triggers: {list(trigger_counts.keys())}")
        return trigger_analysis, df_copy
    
    def analyze_engagement_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Find correlations between content features and engagement
        """
        self.logger.info("📈 Analyzing engagement correlations")
        
        correlations = {}
        
        # Hook type performance
        if 'hook_type' in df.columns:
            hook_performance = df.groupby('hook_type')['engagement_rate'].agg(['mean', 'count'])
            correlations['hook_type_performance'] = hook_performance.to_dict()
        
        # Content length vs engagement
        if 'transcript' in df.columns:
            df_temp = df.copy()
            df_temp['transcript_length'] = df_temp['transcript'].astype(str).str.len()
            length_corr = df_temp[['transcript_length', 'engagement_rate']].corr().iloc[0, 1]
            correlations['length_correlation'] = length_corr
        
        # Caption vs transcript performance
        df_temp = df.copy()
        df_temp['caption_length'] = df_temp['caption'].astype(str).str.len()
        df_temp['uses_hashtags'] = df_temp['hashtags'].astype(str).str.len() > 0
        
        # Hashtag analysis
        hashtag_corr = df_temp.groupby('uses_hashtags')['engagement_rate'].mean().to_dict()
        correlations['hashtag_performance'] = hashtag_corr
        
        self.logger.info("✅ Engagement correlation analysis complete")
        return correlations
    
    def generate_viral_insights(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive viral content insights
        """
        self.logger.info("💡 Generating viral content insights")
        
        # Get top performing posts
        top_posts = df.nlargest(5, 'engagement_rate')
        
        insights_prompt = f"""
        Based on analysis of {len(df)} viral posts, generate actionable insights for creating viral AI/tech content.
        
        Top performing posts data:
        """
        
        for idx, (_, post) in enumerate(top_posts.iterrows(), 1):
            insights_prompt += f"\n{idx}. Hook: {post.get('hook', 'N/A')[:100]}"
            insights_prompt += f"\n   Type: {post.get('hook_type', 'unknown')}"
            insights_prompt += f"\n   Engagement: {post['engagement_rate']:.3f}"
            insights_prompt += f"\n   Caption: {post['caption'][:100]}...\n"
        
        insights_prompt += """
        
        Generate specific, actionable insights including:
        
        1. HOOK FORMULAS: 3-5 proven hook templates with examples
        2. CONTENT STRUCTURE: Optimal video flow and timing
        3. ENGAGEMENT TRIGGERS: Psychological elements that drive shares/comments  
        4. TOPIC PATTERNS: What AI/tech topics perform best
        5. CALL-TO-ACTION: Most effective CTAs for this niche
        
        Format as clear, implementable strategies for content creators.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL_GPT4,
                messages=[
                    {"role": "system", "content": "You are a viral content strategist specializing in AI/tech social media."},
                    {"role": "user", "content": insights_prompt}
                ],
                temperature=0.4,
                max_tokens=1500
            )
            
            insights = response.choices[0].message.content
            self.logger.info("✅ Viral insights generated")
            return {"viral_insights": insights}
            
        except Exception as e:
            self.logger.error(f"❌ Insights generation failed: {str(e)}")
            return {"viral_insights": "Insights generation failed"}
    
    def run_complete_analysis(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Run complete pattern analysis pipeline
        """
        self.logger.info(f"🔍 Running complete pattern analysis on {len(df)} posts")
        
        # Extract hooks
        df_with_hooks = self.extract_hooks(df)
        
        # Extract psychological triggers
        trigger_analysis, df_with_triggers = self.extract_psychological_triggers(df_with_hooks)
        
        # Analyze narrative structures
        narrative_analysis = self.analyze_narrative_structure(df_with_triggers)
        
        # Engagement correlations
        engagement_correlations = self.analyze_engagement_correlations(df_with_triggers)
        
        # Generate viral insights
        viral_insights = self.generate_viral_insights(df_with_triggers)
        
        # Combine all analysis results
        complete_analysis = {
            'summary': {
                'total_posts_analyzed': len(df),
                'avg_engagement_rate': df['engagement_rate'].mean(),
                'top_engagement_rate': df['engagement_rate'].max(),
                'analysis_timestamp': pd.Timestamp.now().isoformat()
            },
            'hook_analysis': df_with_triggers.groupby('hook_type')['engagement_rate'].agg(['count', 'mean']).to_dict(),
            'psychological_triggers': trigger_analysis,
            'engagement_correlations': engagement_correlations,
            **narrative_analysis,
            **viral_insights
        }
        
        self.logger.info("✅ Complete pattern analysis finished")
        return df_with_triggers, complete_analysis
    
    def save_analysis(self, analysis: Dict[str, Any], filename: str) -> bool:
        """
        Save analysis results to JSON file
        """
        try:
            with open(filename, 'w') as f:
                json.dump(analysis, f, indent=2, default=str)
            self.logger.info(f"💾 Saved analysis to {filename}")
            return True
        except Exception as e:
            self.logger.error(f"❌ Failed to save analysis: {str(e)}")
            return False