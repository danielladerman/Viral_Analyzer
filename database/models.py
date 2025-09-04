"""
Database models for the Viral Content Analyzer
"""

from datetime import datetime
from sqlalchemy import create_engine, Column, Integer, String, Text, Float, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
from sqlalchemy.sql import func
import os
from typing import Optional

Base = declarative_base()

class Creator(Base):
    """Instagram creators we're tracking"""
    __tablename__ = 'creators'
    
    id = Column(Integer, primary_key=True)
    username = Column(String(255), unique=True, nullable=False)
    full_name = Column(String(255))
    bio = Column(Text)
    followers_count = Column(Integer)
    following_count = Column(Integer)
    posts_count = Column(Integer)
    niche = Column(String(100))  # e.g., 'AI tools', 'productivity', 'tech'
    is_active = Column(Boolean, default=True)
    last_scraped = Column(DateTime)
    collection_status = Column(String(50), default='pending')  # pending, active, paused, completed
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    posts = relationship("Post", back_populates="creator", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Creator(username='{self.username}', niche='{self.niche}')>"

class Post(Base):
    """Instagram posts with all metrics and content"""
    __tablename__ = 'posts'
    
    id = Column(Integer, primary_key=True)
    creator_id = Column(Integer, ForeignKey('creators.id'), nullable=False)
    
    # Instagram data
    post_id = Column(String(255), unique=True, nullable=False)  # Instagram's post ID
    url = Column(String(500), nullable=False)
    post_type = Column(String(50))  # Video, Sidecar, Image
    timestamp = Column(DateTime)  # When post was published
    
    # Content
    caption = Column(Text)
    hashtags = Column(Text)  # Comma-separated hashtags
    transcript = Column(Text)  # For video content
    
    # Engagement metrics
    likes = Column(Integer, default=0)
    comments = Column(Integer, default=0) 
    views = Column(Integer, default=0)
    shares = Column(Integer, default=0)
    saves = Column(Integer, default=0)
    engagement_rate = Column(Float, default=0.0)
    viral_score = Column(Float, default=0.0)  # Our calculated viral score
    
    # Media URLs
    video_url = Column(String(1000))
    thumbnail_url = Column(String(1000))
    
    # Analysis data
    hook_type = Column(String(50))  # question, shock, story, etc.
    psychological_triggers = Column(JSON)  # List of triggers identified
    content_themes = Column(JSON)  # AI-identified themes
    
    # Quality control
    is_validated = Column(Boolean, default=False)  # Human reviewed
    is_viral = Column(Boolean, default=False)  # Meets viral criteria
    exclude_from_analysis = Column(Boolean, default=False)  # Quality issues
    notes = Column(Text)  # Human notes about the post
    
    # Metadata
    scraped_at = Column(DateTime, default=func.now())
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    creator = relationship("Creator", back_populates="posts")
    pattern_examples = relationship("PatternExample", back_populates="post")
    
    @property
    def total_engagement(self):
        return self.likes + self.comments + (self.shares or 0) + (self.saves or 0)
    
    @property
    def hashtag_list(self):
        if not self.hashtags:
            return []
        return [tag.strip() for tag in self.hashtags.split(',') if tag.strip()]
    
    def __repr__(self):
        return f"<Post(post_id='{self.post_id}', engagement_rate={self.engagement_rate})>"

class Pattern(Base):
    """Identified viral patterns and insights"""
    __tablename__ = 'patterns'
    
    id = Column(Integer, primary_key=True)
    pattern_type = Column(String(100), nullable=False)  # hook_type, psychological_trigger, content_structure
    pattern_name = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    
    # Effectiveness metrics
    effectiveness_score = Column(Float, default=0.0)  # 0-1 score
    frequency_count = Column(Integer, default=0)  # How often this pattern appears
    avg_engagement_rate = Column(Float, default=0.0)  # Average engagement for posts with this pattern
    success_rate = Column(Float, default=0.0)  # % of posts with this pattern that go viral
    
    # Context
    best_niches = Column(JSON)  # Niches where this pattern works best
    time_relevance = Column(String(50))  # current, trending, declining
    content_types = Column(JSON)  # video, image, carousel
    
    # Quality control
    is_validated = Column(Boolean, default=False)
    confidence_level = Column(String(20))  # high, medium, low
    created_by = Column(String(100), default='system')  # system or analyst name
    
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    # Relationships
    examples = relationship("PatternExample", back_populates="pattern")
    
    def __repr__(self):
        return f"<Pattern(name='{self.pattern_name}', score={self.effectiveness_score})>"

class PatternExample(Base):
    """Links patterns to specific post examples"""
    __tablename__ = 'pattern_examples'
    
    id = Column(Integer, primary_key=True)
    pattern_id = Column(Integer, ForeignKey('patterns.id'), nullable=False)
    post_id = Column(Integer, ForeignKey('posts.id'), nullable=False)
    
    # How well this post demonstrates the pattern
    relevance_score = Column(Float, default=1.0)  # 0-1
    notes = Column(Text)  # Why this is a good example
    
    created_at = Column(DateTime, default=func.now())
    
    # Relationships
    pattern = relationship("Pattern", back_populates="examples")
    post = relationship("Post", back_populates="pattern_examples")

class Hashtag(Base):
    """Popular hashtags and their performance metrics"""
    __tablename__ = 'hashtags'
    
    id = Column(Integer, primary_key=True)
    tag = Column(String(255), unique=True, nullable=False)
    
    # Performance metrics
    frequency_count = Column(Integer, default=0)
    avg_engagement_rate = Column(Float, default=0.0)
    viral_posts_count = Column(Integer, default=0)  # Posts with this tag that went viral
    
    # Trend data
    trending_score = Column(Float, default=0.0)  # Current trend momentum
    best_niches = Column(JSON)  # Niches where this hashtag performs best
    
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<Hashtag(tag='#{self.tag}', frequency={self.frequency_count})>"

class AnalysisSession(Base):
    """Track analysis runs and their results"""
    __tablename__ = 'analysis_sessions'
    
    id = Column(Integer, primary_key=True)
    session_name = Column(String(255))
    
    # Session parameters
    creators_analyzed = Column(JSON)  # List of creator IDs
    posts_analyzed_count = Column(Integer, default=0)
    analysis_type = Column(String(100))  # pattern_discovery, trend_analysis, etc.
    
    # Results
    patterns_discovered = Column(Integer, default=0)
    insights_generated = Column(Text)  # JSON string of key insights
    
    # Status
    status = Column(String(50), default='running')  # running, completed, failed
    error_message = Column(Text)
    
    created_at = Column(DateTime, default=func.now())
    completed_at = Column(DateTime)
    
    def __repr__(self):
        return f"<AnalysisSession(name='{self.session_name}', status='{self.status}')>"

class ScriptGeneration(Base):
    """Track script generation requests and results"""
    __tablename__ = 'script_generations'
    
    id = Column(Integer, primary_key=True)
    
    # Input
    user_prompt = Column(Text, nullable=False)  # User's idea or request
    target_niche = Column(String(100))
    desired_style = Column(String(100))  # based on which creators/patterns
    
    # Generation parameters
    patterns_used = Column(JSON)  # List of pattern IDs used
    confidence_score = Column(Float)  # How confident we are in this script
    
    # Output
    generated_script = Column(Text)
    hook_used = Column(String(500))
    psychological_triggers_used = Column(JSON)
    estimated_performance = Column(Float)  # Predicted engagement rate
    
    # Metadata
    generation_model = Column(String(100), default='gpt-4')
    generation_time_seconds = Column(Float)
    
    created_at = Column(DateTime, default=func.now())
    
    def __repr__(self):
        return f"<ScriptGeneration(prompt='{self.user_prompt[:50]}...', confidence={self.confidence_score})>"

# Database connection and session management
class DatabaseManager:
    def __init__(self, database_url: Optional[str] = None):
        if database_url is None:
            # Default to SQLite for development, PostgreSQL for production
            db_path = os.path.join(os.path.dirname(__file__), '../data/viral_content.db')
            database_url = f"sqlite:///{db_path}"
        
        self.engine = create_engine(database_url)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
    
    def create_all_tables(self):
        """Create all tables in the database"""
        Base.metadata.create_all(bind=self.engine)
    
    def get_session(self):
        """Get a database session"""
        return self.SessionLocal()
    
    def drop_all_tables(self):
        """Drop all tables (use with caution!)"""
        Base.metadata.drop_all(bind=self.engine)

# Global database manager instance
db_manager = DatabaseManager()