"""
Agent 2: Video Transcription Agent
Converts video content to text using OpenAI Whisper
"""

import logging
import pandas as pd
import os
import requests
import tempfile
from pathlib import Path
from typing import Optional, Dict
import openai
import yt_dlp
import config

class VideoTranscriber:
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        openai.api_key = config.OPENAI_API_KEY
        self.client = openai.OpenAI(api_key=config.OPENAI_API_KEY)
        
    def download_video(self, video_url: str, output_path: str) -> Optional[str]:
        """
        Download video from URL using yt-dlp
        """
        try:
            self.logger.info(f"📥 Downloading video from: {video_url}")
            
            ydl_opts = {
                'outtmpl': f'{output_path}/%(id)s.%(ext)s',
                'format': 'best[height<=720]/best',  # Limit quality to save bandwidth
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=True)
                filename = ydl.prepare_filename(info)
                
            self.logger.info(f"✅ Downloaded video: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"❌ Failed to download video {video_url}: {str(e)}")
            return None
    
    def download_video_direct(self, video_url: str, output_dir: str) -> Optional[str]:
        """
        Direct download for simple video URLs
        """
        try:
            self.logger.info(f"📥 Direct downloading: {video_url}")
            
            response = requests.get(video_url, stream=True, timeout=30)
            response.raise_for_status()
            
            # Create filename from URL
            filename = f"{output_dir}/video_{hash(video_url)}.mp4"
            
            with open(filename, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            self.logger.info(f"✅ Downloaded video: {filename}")
            return filename
            
        except Exception as e:
            self.logger.error(f"❌ Failed to direct download {video_url}: {str(e)}")
            return None
    
    def transcribe_audio_file(self, audio_path: str) -> Optional[Dict]:
        """
        Transcribe audio file using OpenAI Whisper
        """
        try:
            self.logger.info(f"🎤 Transcribing audio file: {audio_path}")
            
            with open(audio_path, "rb") as audio_file:
                transcript = self.client.audio.transcriptions.create(
                    model=config.OPENAI_MODEL_WHISPER,
                    file=audio_file,
                    response_format="verbose_json",
                    timestamp_granularities=["word"]
                )
            
            result = {
                'text': transcript.text,
                'duration': getattr(transcript, 'duration', 0),
                'words': getattr(transcript, 'words', []),
                'segments': getattr(transcript, 'segments', [])
            }
            
            self.logger.info(f"✅ Transcribed {len(result['text'])} characters")
            return result
            
        except Exception as e:
            self.logger.error(f"❌ Transcription failed for {audio_path}: {str(e)}")
            return None
    
    def extract_audio_from_video(self, video_path: str) -> Optional[str]:
        """
        Extract audio from video file using moviepy
        """
        try:
            from moviepy.editor import VideoFileClip
            
            self.logger.info(f"🔊 Extracting audio from: {video_path}")
            
            # Create audio filename
            audio_path = video_path.replace('.mp4', '.wav').replace('.mov', '.wav')
            
            # Extract audio
            video = VideoFileClip(video_path)
            audio = video.audio
            audio.write_audiofile(audio_path, verbose=False, logger=None)
            
            # Clean up
            audio.close()
            video.close()
            
            self.logger.info(f"✅ Extracted audio: {audio_path}")
            return audio_path
            
        except Exception as e:
            self.logger.error(f"❌ Audio extraction failed: {str(e)}")
            return None
    
    def transcribe_video_url(self, video_url: str, post_id: str) -> Optional[Dict]:
        """
        Complete pipeline: download video -> extract audio -> transcribe
        """
        temp_dir = tempfile.mkdtemp()
        
        try:
            # Try to download the video
            video_path = self.download_video_direct(video_url, temp_dir)
            if not video_path:
                video_path = self.download_video(video_url, temp_dir)
            
            if not video_path:
                self.logger.error(f"❌ Could not download video: {video_url}")
                return None
            
            # Extract audio
            audio_path = self.extract_audio_from_video(video_path)
            if not audio_path:
                return None
            
            # Transcribe
            transcript = self.transcribe_audio_file(audio_path)
            
            # Save transcript
            if transcript:
                transcript_file = f"{config.TRANSCRIPTS_DIR}/{post_id}_transcript.txt"
                with open(transcript_file, 'w') as f:
                    f.write(transcript['text'])
                self.logger.info(f"💾 Saved transcript: {transcript_file}")
            
            return transcript
            
        finally:
            # Clean up temporary files
            import shutil
            shutil.rmtree(temp_dir, ignore_errors=True)
    
    def process_dataframe(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Process entire DataFrame of scraped posts, adding transcriptions
        """
        self.logger.info(f"🎬 Processing {len(df)} posts for transcription")
        
        # Create transcripts directory
        Path(config.TRANSCRIPTS_DIR).mkdir(parents=True, exist_ok=True)
        
        transcripts = []
        successful_transcriptions = 0
        
        for idx, row in df.iterrows():
            video_url = row.get('video_url', '')
            post_id = row.get('post_id', f'post_{idx}')
            
            self.logger.info(f"📹 Processing {idx+1}/{len(df)}: {post_id}")
            
            if not video_url or video_url == '':
                self.logger.warning(f"⚠️ No video URL for post {post_id}")
                transcripts.append('')
                continue
            
            # Transcribe video
            transcript_data = self.transcribe_video_url(video_url, post_id)
            
            if transcript_data and transcript_data.get('text'):
                transcripts.append(transcript_data['text'])
                successful_transcriptions += 1
                self.logger.info(f"✅ Transcribed post {post_id}")
            else:
                transcripts.append('')
                self.logger.warning(f"❌ Failed to transcribe post {post_id}")
        
        # Add transcripts to DataFrame
        df_copy = df.copy()
        df_copy['transcript'] = transcripts
        
        success_rate = (successful_transcriptions / len(df)) * 100
        self.logger.info(f"📊 Transcription complete: {successful_transcriptions}/{len(df)} ({success_rate:.1f}% success rate)")
        
        return df_copy
    
    def create_sample_transcripts(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Add sample transcripts for testing purposes
        """
        self.logger.info("📝 Adding sample transcripts for testing")
        
        sample_transcripts = [
            "Hey everyone! Today I want to show you this incredible AI tool that's going to change everything. Watch this - I just paste in my idea and boom! It generates a complete business plan in seconds. This is insane! The level of detail is incredible. If you're not using AI for your business yet, you're already behind. Link in bio to try it yourself!",
            
            "Most people don't know this ChatGPT trick that can save you hours every day. Ready? Here's what you do. Instead of asking one question at a time, you create what I call a 'mega prompt'. Watch this transformation. I ask it to analyze my email, prioritize tasks, and create responses - all in one go. This single prompt just replaced my entire morning routine. Try this and thank me later!",
            
            "I just discovered this AI that writes code better than most developers. No joke. I gave it a complex problem that took me 3 hours last week, and it solved it in 30 seconds. Here's the crazy part - the code actually works perfectly. This is either the future or I need to change careers. What do you think? Are we all getting replaced?",
        ]
        
        df_copy = df.copy()
        
        # Assign sample transcripts cyclically
        transcripts = []
        for i in range(len(df)):
            transcripts.append(sample_transcripts[i % len(sample_transcripts)])
        
        df_copy['transcript'] = transcripts
        return df_copy