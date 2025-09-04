"""
Agent 4: Script Generation Agent
Generates viral scripts based on pattern analysis and user preferences
"""

import logging
import json
import pandas as pd
from typing import Dict, List, Any, Optional
from datetime import datetime
import openai
import random
import config

class ScriptGenerator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
    def extract_top_patterns(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract the most effective patterns from analysis data
        """
        self.logger.info("📊 Extracting top performing patterns")
        
        top_patterns = {
            'best_hooks': [],
            'effective_triggers': [],
            'winning_structures': [],
            'cta_strategies': []
        }
        
        # Extract hook patterns from analysis
        if 'hook_analysis' in analysis:
            hook_data = analysis['hook_analysis']
            if 'mean' in hook_data:
                sorted_hooks = sorted(hook_data['mean'].items(), key=lambda x: x[1], reverse=True)
                top_patterns['best_hooks'] = sorted_hooks[:3]
        
        # Extract psychological triggers
        if 'psychological_triggers' in analysis and 'most_common_triggers' in analysis['psychological_triggers']:
            top_patterns['effective_triggers'] = analysis['psychological_triggers']['most_common_triggers']
        
        self.logger.info(f"✅ Extracted patterns: {len(top_patterns['best_hooks'])} hooks, {len(top_patterns['effective_triggers'])} triggers")
        return top_patterns
    
    def generate_hook_variations(self, hook_types: List[str], topic: str) -> List[Dict[str, str]]:
        """
        Generate multiple hook variations for different types
        """
        self.logger.info(f"🎣 Generating hook variations for topic: {topic}")
        
        hook_templates = {
            'question': [
                f"Did you know {topic} can actually...",
                f"What if I told you {topic} could...", 
                f"Have you ever wondered why {topic}...",
                f"Why do most people get {topic} completely wrong?"
            ],
            'shock': [
                f"This {topic} discovery will blow your mind...",
                f"I can't believe what {topic} just did...",
                f"This {topic} result is absolutely insane...",
                f"You won't believe what happened when I tried {topic}..."
            ],
            'story': [
                f"Last week I discovered something about {topic} that changed everything...",
                f"So I was working with {topic} yesterday and...",
                f"Today I'm going to show you my {topic} breakthrough...",
                f"Here's what happened when I used {topic} for the first time..."
            ],
            'controversy': [
                f"Everyone gets {topic} wrong. Here's why...",
                f"Most people think {topic} is..., but they're missing this...",
                f"The {topic} advice everyone gives is actually terrible...",
                f"Stop doing {topic} the hard way. Here's the secret..."
            ],
            'benefit': [
                f"Here's how {topic} can save you hours every day...",
                f"I'll show you exactly how to use {topic} to...",
                f"This {topic} technique will transform your...",
                f"Want to 10x your results with {topic}? Do this..."
            ]
        }
        
        hooks = []
        for hook_type in hook_types:
            if hook_type in hook_templates:
                for template in hook_templates[hook_type]:
                    hooks.append({
                        'type': hook_type,
                        'hook': template,
                        'template': True
                    })
        
        return hooks[:10]  # Return top 10 variations
    
    def create_script_structure(self, hook: str, hook_type: str, topic: str, psychological_triggers: List[str]) -> Dict[str, str]:
        """
        Create a complete script structure based on viral patterns
        """
        structure = {
            'hook': hook,
            'hook_type': hook_type,
            'build_up': '',
            'value_delivery': '',
            'proof_elements': '',
            'call_to_action': '',
            'psychological_triggers_used': psychological_triggers
        }
        
        # Build-up templates based on hook type
        buildups = {
            'question': f"Most people don't realize this about {topic}, but I'm about to show you something that will change your perspective completely.",
            'shock': f"I know that sounds crazy, but stick with me for the next 30 seconds and I'll prove it to you.",
            'story': f"What I discovered completely changed how I think about {topic}, and I know it'll do the same for you.",
            'controversy': f"I used to think the same thing until I discovered this approach that actually works.",
            'benefit': f"This isn't just theory - I've tested this with real results, and the difference is incredible."
        }
        
        structure['build_up'] = buildups.get(hook_type, buildups['benefit'])
        
        # Value delivery templates
        structure['value_delivery'] = f"Here's exactly what you need to know about {topic}: [SPECIFIC STEPS/INSIGHTS]. This approach works because [REASON], and here's the proof..."
        
        # Proof elements
        proofs = [
            "I've tested this with dozens of clients and the results speak for themselves",
            "The data shows a 300% improvement when you do it this way",
            "This technique is backed by the latest research in AI and productivity",
            "I've been using this approach for months and it's transformed my workflow"
        ]
        structure['proof_elements'] = random.choice(proofs)
        
        # Call to action
        ctas = [
            "Try this approach today and let me know your results in the comments",
            "Follow for more AI tips that actually work",
            "Save this post and share it with someone who needs to see this",
            "What other AI tools should I break down next? Comment below",
            "Link in bio for the full tutorial on how to set this up"
        ]
        structure['call_to_action'] = random.choice(ctas)
        
        return structure
    
    def generate_complete_script(self, script_structure: Dict[str, str], topic: str, user_style: str = None) -> str:
        """
        Generate a complete, polished script using GPT-4
        """
        self.logger.info(f"✍️ Generating complete script for topic: {topic}")
        
        user_voice = user_style or config.BRAND_VOICE
        
        generation_prompt = f"""
        Create a viral 30-60 second social media script for AI/tech content.
        
        Topic: {topic}
        Brand Voice: {user_voice}
        Content Niche: {config.CONTENT_NICHE}
        
        Script Structure to Follow:
        - Hook ({script_structure['hook_type']}): {script_structure['hook']}
        - Build-up: {script_structure['build_up']}
        - Value Delivery: {script_structure['value_delivery']}
        - Proof: {script_structure['proof_elements']}
        - Call to Action: {script_structure['call_to_action']}
        
        Psychological Triggers to Include: {', '.join(script_structure['psychological_triggers_used'])}
        
        Requirements:
        - 30-60 seconds when spoken (roughly 75-150 words)
        - Conversational, engaging tone
        - Specific, actionable content
        - Strong hook that grabs attention immediately
        - Clear value proposition
        - Compelling call to action
        - Optimized for social media (Instagram/TikTok style)
        
        Format as a ready-to-read script with natural speech patterns and pauses marked with [PAUSE] where appropriate.
        """
        
        try:
            response = self.client.chat.completions.create(
                model=config.OPENAI_MODEL_GPT4,
                messages=[
                    {"role": "system", "content": "You are an expert social media script writer specializing in viral AI/tech content. Write scripts that sound natural, conversational, and highly engaging."},
                    {"role": "user", "content": generation_prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            script = response.choices[0].message.content.strip()
            self.logger.info("✅ Complete script generated")
            return script
            
        except Exception as e:
            self.logger.error(f"❌ Script generation failed: {str(e)}")
            return self._generate_fallback_script(script_structure, topic)
    
    def _generate_fallback_script(self, structure: Dict[str, str], topic: str) -> str:
        """
        Generate a basic script without GPT-4 as fallback
        """
        self.logger.info("📝 Generating fallback script")
        
        script = f"""
        {structure['hook']}
        
        [PAUSE]
        
        {structure['build_up']}
        
        [PAUSE]
        
        Here's what you need to know about {topic}: This approach will save you hours and deliver better results than traditional methods.
        
        [PAUSE]
        
        {structure['proof_elements']}.
        
        [PAUSE]
        
        {structure['call_to_action']}!
        """
        
        return script.strip()
    
    def generate_multiple_scripts(self, analysis: Dict[str, Any], topics: List[str], count: int = 5) -> List[Dict[str, Any]]:
        """
        Generate multiple script variations based on analysis
        """
        self.logger.info(f"🎬 Generating {count} scripts for topics: {topics}")
        
        # Extract top patterns
        patterns = self.extract_top_patterns(analysis)
        
        # Get top hook types
        top_hook_types = [hook[0] for hook in patterns['best_hooks']] if patterns['best_hooks'] else ['question', 'shock', 'benefit']
        
        # Get effective triggers  
        effective_triggers = [trigger[0] for trigger in patterns['effective_triggers']] if patterns['effective_triggers'] else ['curiosity_gap', 'social_proof']
        
        scripts = []
        
        for i in range(count):
            # Rotate through topics
            topic = topics[i % len(topics)]
            
            # Select hook type and psychological triggers
            hook_type = top_hook_types[i % len(top_hook_types)]
            selected_triggers = random.sample(effective_triggers, min(2, len(effective_triggers)))
            
            # Generate hook variations
            hook_variations = self.generate_hook_variations([hook_type], topic)
            selected_hook = hook_variations[0]['hook'] if hook_variations else f"Here's what you need to know about {topic}..."
            
            # Create structure
            structure = self.create_script_structure(selected_hook, hook_type, topic, selected_triggers)
            
            # Generate complete script
            complete_script = self.generate_complete_script(structure, topic)
            
            # Calculate estimated duration (assuming 150 words per minute)
            word_count = len(complete_script.split())
            estimated_duration = (word_count / 150) * 60  # seconds
            
            script_data = {
                'id': f'script_{i+1}',
                'topic': topic,
                'hook_type': hook_type,
                'psychological_triggers': selected_triggers,
                'structure': structure,
                'complete_script': complete_script,
                'word_count': word_count,
                'estimated_duration_seconds': int(estimated_duration),
                'generated_at': datetime.now().isoformat()
            }
            
            scripts.append(script_data)
            
        self.logger.info(f"✅ Generated {len(scripts)} complete scripts")
        return scripts
    
    def optimize_scripts_for_user(self, scripts: List[Dict[str, Any]], user_preferences: Dict[str, Any] = None) -> List[Dict[str, Any]]:
        """
        Optimize generated scripts based on user preferences and performance data
        """
        self.logger.info("🎯 Optimizing scripts for user preferences")
        
        # Default user preferences
        default_prefs = {
            'preferred_length': 45,  # seconds
            'preferred_hook_types': ['question', 'shock', 'benefit'],
            'avoid_hook_types': ['controversy'],
            'brand_voice': config.BRAND_VOICE,
            'content_focus': config.CONTENT_NICHE
        }
        
        prefs = {**default_prefs, **(user_preferences or {})}
        
        optimized_scripts = []
        
        for script in scripts:
            # Calculate compatibility score
            score = 0
            
            # Length preference (closer to preferred length = higher score)
            length_diff = abs(script['estimated_duration_seconds'] - prefs['preferred_length'])
            length_score = max(0, 100 - length_diff * 2)  # Penalty for every second difference
            score += length_score * 0.3
            
            # Hook type preference
            if script['hook_type'] in prefs['preferred_hook_types']:
                score += 30
            elif script['hook_type'] in prefs.get('avoid_hook_types', []):
                score -= 20
            
            # Trigger effectiveness (based on analysis)
            score += len(script['psychological_triggers']) * 10
            
            # Add readability score (simple heuristic)
            words = script['complete_script'].split()
            avg_word_length = sum(len(word) for word in words) / len(words)
            readability_score = max(0, 100 - (avg_word_length - 4) * 10)  # Prefer shorter words
            score += readability_score * 0.2
            
            script['optimization_score'] = round(score, 2)
            script['optimization_factors'] = {
                'length_score': round(length_score, 1),
                'hook_preference': script['hook_type'] in prefs['preferred_hook_types'],
                'trigger_count': len(script['psychological_triggers']),
                'readability_score': round(readability_score, 1)
            }
            
            optimized_scripts.append(script)
        
        # Sort by optimization score
        optimized_scripts.sort(key=lambda x: x['optimization_score'], reverse=True)
        
        self.logger.info(f"✅ Optimized {len(optimized_scripts)} scripts")
        return optimized_scripts
    
    def save_scripts(self, scripts: List[Dict[str, Any]], filename_prefix: str = "generated_scripts") -> bool:
        """
        Save generated scripts to files
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Save as JSON
            json_filename = f"{config.SCRIPTS_DIR}/{filename_prefix}_{timestamp}.json"
            with open(json_filename, 'w') as f:
                json.dump(scripts, f, indent=2, default=str)
            
            # Save as readable text
            txt_filename = f"{config.SCRIPTS_DIR}/{filename_prefix}_{timestamp}.txt"
            with open(txt_filename, 'w') as f:
                f.write("GENERATED VIRAL SCRIPTS\n")
                f.write("=" * 50 + "\n\n")
                
                for i, script in enumerate(scripts, 1):
                    f.write(f"SCRIPT #{i}\n")
                    f.write(f"Topic: {script['topic']}\n")
                    f.write(f"Hook Type: {script['hook_type']}\n")
                    f.write(f"Duration: {script['estimated_duration_seconds']} seconds\n")
                    f.write(f"Score: {script.get('optimization_score', 'N/A')}\n")
                    f.write(f"Triggers: {', '.join(script['psychological_triggers'])}\n")
                    f.write("-" * 40 + "\n\n")
                    f.write(script['complete_script'])
                    f.write("\n\n" + "=" * 50 + "\n\n")
            
            self.logger.info(f"💾 Saved scripts to {json_filename} and {txt_filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to save scripts: {str(e)}")
            return False
    
    def run_script_generation(self, analysis: Dict[str, Any], topics: List[str] = None) -> List[Dict[str, Any]]:
        """
        Run complete script generation pipeline
        """
        if not topics:
            topics = [
                "ChatGPT productivity hacks",
                "AI automation tools", 
                "No-code AI solutions",
                "AI for content creation",
                "Future of AI technology"
            ]
        
        self.logger.info(f"🚀 Running complete script generation for {len(topics)} topics")
        
        # Generate multiple scripts
        scripts = self.generate_multiple_scripts(analysis, topics, count=5)
        
        # Optimize for user preferences
        optimized_scripts = self.optimize_scripts_for_user(scripts)
        
        # Save results
        self.save_scripts(optimized_scripts, "viral_scripts")
        
        self.logger.info(f"✅ Script generation complete. Generated {len(optimized_scripts)} optimized scripts")
        return optimized_scripts