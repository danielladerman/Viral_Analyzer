"""
Agent 5: Orchestrator Agent
Manages the complete multi-agent pipeline and coordinates all operations
"""

import logging
import pandas as pd
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
import config

# Import all agents
from .scraper import InstagramScraper
from .transcriber import VideoTranscriber  
from .analyzer import PatternAnalyzer
from .generator import ScriptGenerator

class ViralContentOrchestrator:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Initialize all agents
        self.scraper = InstagramScraper()
        self.transcriber = VideoTranscriber()
        self.analyzer = PatternAnalyzer()
        self.generator = ScriptGenerator()
        
        # Pipeline state
        self.pipeline_state = {
            'session_id': self.session_id,
            'start_time': datetime.now().isoformat(),
            'current_stage': 'initialized',
            'stages_completed': [],
            'errors': [],
            'data_files': {}
        }
        
    def validate_environment(self) -> bool:
        """
        Validate that all required API keys and dependencies are available
        """
        self.logger.info("🔍 Validating environment and dependencies")
        
        validation_errors = []
        
        # Check API keys
        if config.APIFY_TOKEN == "your-apify-token-here":
            validation_errors.append("APIFY_TOKEN not configured")
            
        if config.OPENAI_API_KEY == "your-openai-api-key-here":
            validation_errors.append("OPENAI_API_KEY not configured")
        
        # Check directories exist
        required_dirs = [
            config.DATA_DIR,
            config.OUTPUT_DIR,
            config.TRANSCRIPTS_DIR,
            config.SCRIPTS_DIR
        ]
        
        for directory in required_dirs:
            if not os.path.exists(directory):
                try:
                    Path(directory).mkdir(parents=True, exist_ok=True)
                    self.logger.info(f"📁 Created directory: {directory}")
                except Exception as e:
                    validation_errors.append(f"Cannot create directory {directory}: {str(e)}")
        
        if validation_errors:
            for error in validation_errors:
                self.logger.error(f"❌ Validation error: {error}")
            return False
        
        self.logger.info("✅ Environment validation passed")
        return True
    
    def run_stage_1_scraping(self, use_sample_data: bool = False) -> Tuple[bool, pd.DataFrame]:
        """
        Stage 1: Data Collection - Scrape Instagram posts
        """
        self.logger.info("🎬 STAGE 1: Instagram Data Scraping")
        self.pipeline_state['current_stage'] = 'scraping'
        
        try:
            if use_sample_data:
                self.logger.info("📝 Using sample data for testing")
                df = self.scraper.get_sample_data()
            else:
                # Scrape real data from configured accounts
                df = self.scraper.scrape_multiple_accounts(config.TARGET_ACCOUNTS)
                
                # Fallback to sample data if scraping fails
                if df.empty:
                    self.logger.warning("⚠️ Scraping failed, falling back to sample data")
                    df = self.scraper.get_sample_data()
            
            # Save scraped data
            raw_data_file = f"{config.DATA_DIR}/raw/scraped_data_{self.session_id}.csv"
            success = self.scraper.save_data(df, raw_data_file)
            
            if success:
                self.pipeline_state['data_files']['scraped_data'] = raw_data_file
                self.pipeline_state['stages_completed'].append('scraping')
                self.logger.info(f"✅ STAGE 1 COMPLETE: Scraped {len(df)} posts")
                return True, df
            else:
                raise Exception("Failed to save scraped data")
                
        except Exception as e:
            error_msg = f"Stage 1 failed: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            self.pipeline_state['errors'].append(error_msg)
            return False, pd.DataFrame()
    
    def run_stage_2_transcription(self, df: pd.DataFrame, use_sample_transcripts: bool = True) -> Tuple[bool, pd.DataFrame]:
        """
        Stage 2: Video Transcription - Convert videos to text
        """
        self.logger.info("🎤 STAGE 2: Video Transcription")
        self.pipeline_state['current_stage'] = 'transcription'
        
        try:
            if use_sample_transcripts:
                self.logger.info("📝 Using sample transcripts for MVP testing")
                df_with_transcripts = self.transcriber.create_sample_transcripts(df)
            else:
                # Real transcription (may take longer and cost API credits)
                df_with_transcripts = self.transcriber.process_dataframe(df)
            
            # Save transcribed data
            transcribed_data_file = f"{config.DATA_DIR}/processed/transcribed_data_{self.session_id}.csv"
            df_with_transcripts.to_csv(transcribed_data_file, index=False)
            
            self.pipeline_state['data_files']['transcribed_data'] = transcribed_data_file
            self.pipeline_state['stages_completed'].append('transcription')
            self.logger.info(f"✅ STAGE 2 COMPLETE: Transcribed {len(df_with_transcripts)} posts")
            return True, df_with_transcripts
            
        except Exception as e:
            error_msg = f"Stage 2 failed: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            self.pipeline_state['errors'].append(error_msg)
            return False, df
    
    def run_stage_3_analysis(self, df: pd.DataFrame) -> Tuple[bool, Dict[str, Any], pd.DataFrame]:
        """
        Stage 3: Pattern Analysis - Analyze viral content patterns
        """
        self.logger.info("🔍 STAGE 3: Pattern Analysis")
        self.pipeline_state['current_stage'] = 'analysis'
        
        try:
            # Run complete analysis
            analyzed_df, analysis_results = self.analyzer.run_complete_analysis(df)
            
            # Save analysis results
            analysis_file = f"{config.OUTPUT_DIR}/patterns/analysis_results_{self.session_id}.json"
            self.analyzer.save_analysis(analysis_results, analysis_file)
            
            # Save analyzed data
            analyzed_data_file = f"{config.DATA_DIR}/processed/analyzed_data_{self.session_id}.csv"
            analyzed_df.to_csv(analyzed_data_file, index=False)
            
            self.pipeline_state['data_files']['analysis_results'] = analysis_file
            self.pipeline_state['data_files']['analyzed_data'] = analyzed_data_file
            self.pipeline_state['stages_completed'].append('analysis')
            self.logger.info("✅ STAGE 3 COMPLETE: Pattern analysis finished")
            return True, analysis_results, analyzed_df
            
        except Exception as e:
            error_msg = f"Stage 3 failed: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            self.pipeline_state['errors'].append(error_msg)
            return False, {}, df
    
    def run_stage_4_generation(self, analysis: Dict[str, Any], topics: List[str] = None) -> Tuple[bool, List[Dict[str, Any]]]:
        """
        Stage 4: Script Generation - Generate viral scripts based on analysis
        """
        self.logger.info("✍️ STAGE 4: Script Generation")
        self.pipeline_state['current_stage'] = 'generation'
        
        try:
            # Default topics if none provided
            if not topics:
                topics = [
                    "ChatGPT productivity hacks that actually work",
                    "AI automation tools for creators",
                    "No-code AI solutions everyone should know",
                    "AI content creation workflows",
                    "Future-proof AI skills for 2024"
                ]
            
            # Generate scripts
            generated_scripts = self.generator.run_script_generation(analysis, topics)
            
            # Save generation results
            scripts_file = f"{config.SCRIPTS_DIR}/generated_scripts_{self.session_id}.json"
            with open(scripts_file, 'w') as f:
                json.dump(generated_scripts, f, indent=2, default=str)
            
            self.pipeline_state['data_files']['generated_scripts'] = scripts_file
            self.pipeline_state['stages_completed'].append('generation')
            self.logger.info(f"✅ STAGE 4 COMPLETE: Generated {len(generated_scripts)} scripts")
            return True, generated_scripts
            
        except Exception as e:
            error_msg = f"Stage 4 failed: {str(e)}"
            self.logger.error(f"❌ {error_msg}")
            self.pipeline_state['errors'].append(error_msg)
            return False, []
    
    def generate_pipeline_report(self, analysis: Dict[str, Any], scripts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive pipeline execution report
        """
        self.logger.info("📊 Generating pipeline execution report")
        
        end_time = datetime.now()
        start_time = datetime.fromisoformat(self.pipeline_state['start_time'])
        execution_time = (end_time - start_time).total_seconds()
        
        report = {
            'pipeline_summary': {
                'session_id': self.session_id,
                'execution_time_seconds': execution_time,
                'execution_time_formatted': f"{execution_time//60:.0f}m {execution_time%60:.0f}s",
                'stages_completed': self.pipeline_state['stages_completed'],
                'total_stages': 4,
                'success_rate': len(self.pipeline_state['stages_completed']) / 4 * 100,
                'errors': self.pipeline_state['errors']
            },
            'data_summary': {
                'posts_analyzed': analysis.get('summary', {}).get('total_posts_analyzed', 0),
                'avg_engagement_rate': analysis.get('summary', {}).get('avg_engagement_rate', 0),
                'scripts_generated': len(scripts),
                'top_script_score': max([s.get('optimization_score', 0) for s in scripts], default=0)
            },
            'key_insights': {
                'top_hook_types': [],
                'effective_triggers': [],
                'best_performing_script': {}
            },
            'file_outputs': self.pipeline_state['data_files'],
            'recommendations': self._generate_recommendations(analysis, scripts)
        }
        
        # Extract key insights
        if 'hook_analysis' in analysis and 'mean' in analysis['hook_analysis']:
            sorted_hooks = sorted(analysis['hook_analysis']['mean'].items(), key=lambda x: x[1], reverse=True)
            report['key_insights']['top_hook_types'] = sorted_hooks[:3]
        
        if 'psychological_triggers' in analysis and 'most_common_triggers' in analysis['psychological_triggers']:
            report['key_insights']['effective_triggers'] = analysis['psychological_triggers']['most_common_triggers']
        
        if scripts:
            best_script = max(scripts, key=lambda x: x.get('optimization_score', 0))
            report['key_insights']['best_performing_script'] = {
                'topic': best_script.get('topic', 'Unknown'),
                'hook_type': best_script.get('hook_type', 'Unknown'),
                'score': best_script.get('optimization_score', 0)
            }
        
        return report
    
    def _generate_recommendations(self, analysis: Dict[str, Any], scripts: List[Dict[str, Any]]) -> List[str]:
        """
        Generate actionable recommendations based on pipeline results
        """
        recommendations = []
        
        # Hook recommendations
        if 'hook_analysis' in analysis and 'mean' in analysis['hook_analysis']:
            best_hook = max(analysis['hook_analysis']['mean'].items(), key=lambda x: x[1])
            recommendations.append(f"Focus on '{best_hook[0]}' hooks - they have {best_hook[1]:.1%} higher engagement")
        
        # Script recommendations
        if scripts:
            avg_score = sum(s.get('optimization_score', 0) for s in scripts) / len(scripts)
            top_scripts = [s for s in scripts if s.get('optimization_score', 0) > avg_score]
            if top_scripts:
                recommendations.append(f"Consider using the top {len(top_scripts)} scripts - they score above average")
        
        # Content recommendations
        recommendations.append("Test generated scripts and track performance to improve future generations")
        recommendations.append("Use the analysis insights to inform your content strategy")
        
        return recommendations
    
    def save_pipeline_report(self, report: Dict[str, Any]) -> bool:
        """
        Save the complete pipeline report
        """
        try:
            report_file = f"{config.OUTPUT_DIR}/reports/pipeline_report_{self.session_id}.json"
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2, default=str)
            
            # Also create a readable summary
            summary_file = f"{config.OUTPUT_DIR}/reports/pipeline_summary_{self.session_id}.txt"
            with open(summary_file, 'w') as f:
                f.write("VIRAL CONTENT ANALYZER - PIPELINE REPORT\n")
                f.write("=" * 50 + "\n\n")
                
                summary = report['pipeline_summary']
                f.write(f"Session ID: {summary['session_id']}\n")
                f.write(f"Execution Time: {summary['execution_time_formatted']}\n")
                f.write(f"Success Rate: {summary['success_rate']:.1f}%\n")
                f.write(f"Stages Completed: {', '.join(summary['stages_completed'])}\n\n")
                
                data = report['data_summary']
                f.write(f"Posts Analyzed: {data['posts_analyzed']}\n")
                f.write(f"Scripts Generated: {data['scripts_generated']}\n")
                f.write(f"Top Script Score: {data['top_script_score']}\n\n")
                
                f.write("KEY RECOMMENDATIONS:\n")
                for i, rec in enumerate(report['recommendations'], 1):
                    f.write(f"{i}. {rec}\n")
                
                f.write(f"\nGenerated Files:\n")
                for file_type, filepath in report['file_outputs'].items():
                    f.write(f"- {file_type}: {filepath}\n")
            
            self.logger.info(f"💾 Saved pipeline report: {report_file}")
            return True
            
        except Exception as e:
            self.logger.error(f"❌ Failed to save pipeline report: {str(e)}")
            return False
    
    def run_pipeline(self, use_sample_data: bool = False, use_sample_transcripts: bool = True, custom_topics: List[str] = None) -> bool:
        """
        Run the complete multi-agent pipeline
        """
        self.logger.info("🚀 Starting Complete Multi-Agent Pipeline")
        self.logger.info(f"Session ID: {self.session_id}")
        
        # Validate environment
        if not self.validate_environment():
            return False
        
        try:
            # Stage 1: Data Scraping
            success, scraped_df = self.run_stage_1_scraping(use_sample_data)
            if not success or scraped_df.empty:
                self.logger.error("❌ Pipeline failed at Stage 1")
                return False
            
            # Stage 2: Transcription
            success, transcribed_df = self.run_stage_2_transcription(scraped_df, use_sample_transcripts)
            if not success:
                self.logger.error("❌ Pipeline failed at Stage 2")
                return False
            
            # Stage 3: Pattern Analysis
            success, analysis_results, analyzed_df = self.run_stage_3_analysis(transcribed_df)
            if not success:
                self.logger.error("❌ Pipeline failed at Stage 3")
                return False
            
            # Stage 4: Script Generation
            success, generated_scripts = self.run_stage_4_generation(analysis_results, custom_topics)
            if not success:
                self.logger.error("❌ Pipeline failed at Stage 4")
                return False
            
            # Generate and save final report
            final_report = self.generate_pipeline_report(analysis_results, generated_scripts)
            self.save_pipeline_report(final_report)
            
            # Pipeline complete
            self.pipeline_state['current_stage'] = 'completed'
            self.pipeline_state['end_time'] = datetime.now().isoformat()
            
            self.logger.info("🎉 PIPELINE COMPLETED SUCCESSFULLY!")
            self.logger.info(f"📁 Check {config.OUTPUT_DIR} for all generated files")
            self.logger.info(f"🎬 Generated {len(generated_scripts)} ready-to-use scripts")
            
            return True
            
        except Exception as e:
            self.logger.error(f"💥 Pipeline failed with unexpected error: {str(e)}")
            self.pipeline_state['errors'].append(f"Unexpected error: {str(e)}")
            return False