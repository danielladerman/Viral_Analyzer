# Viral Content Analyzer

A sophisticated database-driven system for analyzing viral content patterns on Instagram. This tool helps content creators and marketers identify what makes content go viral by scraping Instagram posts, analyzing engagement patterns, and generating AI-powered content recommendations.

## 🚀 Features

### 🤖 Multi-Specialist Framework
- **5 Specialized Agents**: AI Builder, Storyteller, Marketer, Educator, Cross-Category analyzers
- **Creator categorization** with automatic AI-powered classification
- **Specialist-specific insights** tailored to each content category
- **Cross-pollination analysis** to identify hybrid techniques
- **Performance ranking** within categories and across creators

### 📊 Instagram Scraping
- **Database-driven scraping** using Apify Instagram Scraper
- **Bulk creator processing** with rate limiting
- **Real-time engagement metrics** calculation
- **Viral detection** with configurable thresholds
- **Multi-niche support** with specialized tracking

### 🎙️ Smart Transcription Manager v2.0
- **Mathematical priority scoring** with normalized components (Performance 40%, Value 30%, Strategic 20%, Urgency 10%)
- **ROI optimization** using `Priority² / Cost` formula for exponential weighting
- **Budget management** with monthly tracking and cost estimation
- **Whisper API integration** with $0.006/minute cost calculation
- **Intelligent candidate selection** avoiding transcription of all posts

### 🔍 Advanced Pattern Analysis
- **Cross-creator analysis** to identify viral patterns
- **AI-powered insights** using GPT-4 with specialist prompting
- **Content categorization** by intent, structure, and psychological triggers
- **Engagement rate analysis** and benchmarking
- **Trend momentum tracking** and viral potential scoring

### 🎯 AI-Powered Content Generation
- **Multi-specialist script generation** combining insights from all agent categories
- **Niche-specific recommendations** based on category analysis
- **Style preference matching** using real creator patterns
- **Confidence scoring** and performance prediction
- **Weekly content recommendations** with smart suggestions

### 🌐 Advanced Web Interface
- **Modern Bootstrap 5 UI** with responsive design
- **Specialist analysis dashboards** for each agent category
- **Smart transcription management** with priority visualization
- **Real-time data visualization** with engagement metrics
- **Advanced filtering and sorting** across all data dimensions
- **Creator categorization tools** with expertise level tracking

## 🏗️ Architecture

### Database Schema
- **Creators**: User profiles with Multi-Specialist Framework categorization (ai_builder, storyteller, marketer, educator, personal)
- **Posts**: Content data with engagement metrics, transcription status, and psychological triggers
- **Patterns**: Identified viral content patterns with effectiveness scoring
- **TranscriptionJobs**: Whisper API job tracking with priority scoring and ROI calculations
- **ContentAnalysis**: AI-powered analysis results from specialist agents
- **ScriptGenerations**: AI-generated content recommendations
- **PatternExamples**: Links between patterns and specific post examples

### Multi-Specialist Agent Framework
- **AIBuilderAnalyzer**: Analyzes trending AI tools, tech topics, and product launches
- **StorytellerAnalyzer**: Identifies narrative hooks, story structures, and emotional triggers
- **MarketerAnalyzer**: Extracts growth tactics, persuasion frameworks, and conversion strategies
- **EducatorAnalyzer**: Studies teaching methods, concept simplification, and knowledge retention
- **CrossCategoryAnalyzer**: Discovers hybrid techniques and cross-pollination patterns
- **SmartTranscriptionManager**: v2.0 with mathematical priority scoring and budget optimization

### Core Components
- **DatabaseInstagramScraper**: Handles Instagram data collection with niche categorization
- **DatabasePatternAnalyzer**: Identifies viral patterns using specialist insights
- **DatabaseScriptGenerator**: Creates AI-powered recommendations using multi-agent analysis
- **SmartTranscriptionManager**: Cost-optimized Whisper API transcription with ROI scoring
- **Flask Web UI**: Interactive dashboard with specialist analysis tools

### Project Structure
```
viral-content-analyzer/
├── config.py              # Configuration and API keys
├── database/
│   ├── __init__.py        # Database initialization
│   ├── models.py          # SQLAlchemy database models
│   └── db_manager.py      # Database management utilities
├── agents/
│   ├── db_scraper.py      # Database Instagram scraper
│   ├── db_analyzer.py     # Database pattern analyzer
│   ├── db_script_generator.py # Database script generator
│   ├── specialist_analyzers.py # Multi-Specialist Framework agents
│   ├── smart_transcription_manager.py # Smart Transcription Manager v2.0
│   ├── smart_recommendations.py # Weekly content recommendations
│   └── content_generator.py # AI-powered content generation
├── web_ui/
│   ├── app.py             # Flask web application
│   ├── templates/         # HTML templates
│   │   ├── base.html      # Base template
│   │   ├── index.html     # Dashboard
│   │   ├── scrape.html    # Data collection interface
│   │   ├── analyze.html   # Pattern analysis interface
│   │   ├── generate.html  # Script generation interface
│   │   ├── posts.html     # Posts management interface
│   │   ├── database.html  # Database overview
│   │   ├── categories.html # Creator categorization management
│   │   ├── transcriptions.html # Smart Transcription Manager interface
│   │   ├── specialist_analysis.html # Multi-Specialist Framework dashboard
│   │   ├── content_generation.html # AI content generation
│   │   └── recommendations.html # Weekly recommendations
│   └── static/            # CSS, JS, images
└── requirements.txt       # Python dependencies
```

## 🛠️ Installation

### Prerequisites
- Python 3.9+
- Apify account and API token
- OpenAI API key (for GPT-4 analysis)

### Setup
1. Clone the repository:
```bash
git clone https://github.com/danielladerman/Viral_Analyzer.git
cd Viral_Analyzer
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Configure API keys:
```bash
cp config.example.py config.py
# Edit config.py with your API keys
```

4. Initialize database:
```bash
python -c "from database import db_manager; db_manager.create_all_tables()"
```

5. Run the web interface:
```bash
cd web_ui
python app.py
```

Visit `http://localhost:5001` to access the dashboard.

## 📖 Usage

### 1. Initial Setup & Creator Categorization
- Navigate to "Categories" page
- Click "Initialize Categories" to auto-categorize creators using AI
- Review creator classifications (ai_builder, storyteller, marketer, educator, personal)
- Monitor specialist categories and expertise levels

### 2. Content Collection
- Navigate to "Scrape Data" page
- Enter Instagram creator username  
- Set number of posts to scrape
- Specify creator niche
- Click "Start Scraping"

### 3. Smart Transcription Management
- Go to "Transcriptions" page
- Click "Smart Select" to get priority-ranked transcription candidates
- Review ROI scores and cost estimates
- Select posts for transcription within budget
- Monitor transcription job progress

### 4. Multi-Specialist Analysis
- Access "Specialist Analysis" page
- Run comprehensive analysis across all agent categories
- View AI Builder trending topics
- Analyze Storyteller narrative patterns
- Extract Marketer growth tactics
- Study Educator teaching methods
- Discover cross-category insights

### 5. AI-Powered Content Generation
- Navigate to "Content Generation" page
- Enter your content idea
- System automatically applies insights from all specialist agents
- Generate optimized content using multi-agent analysis
- View confidence scores and performance predictions

### 6. Weekly Recommendations
- Access "Recommendations" page
- Set your content goals
- Receive AI-generated weekly content suggestions
- Get personalized recommendations based on your niche

### 7. Pattern Analysis & Management
- Go to "Analyze Patterns" page
- Run cross-creator pattern analysis
- View viral content patterns
- Monitor effectiveness scores
- Export insights for content planning

### 8. Data Management
- View all creators and posts in "Database" page
- Filter by creator category and niche
- Monitor transcription status and ROI
- Export data for external analysis

## 🔧 Configuration

### Multi-Specialist Framework Settings
- **Creator Categories**: ai_builder, storyteller, marketer, educator, personal
- **Expertise Levels**: expert, intermediate, emerging, unknown
- **Analysis Weights**: Performance (40%), Value (30%), Strategic (20%), Urgency (10%)
- **Cross-pollination Detection**: Automatic hybrid technique identification

### Smart Transcription Manager v2.0
- **Priority Scoring**: Normalized 0-10 scale with weighted components
- **ROI Formula**: `Priority² / Cost` with exponential weighting
- **Budget Management**: Default $50/month limit (configurable)
- **Whisper API Cost**: $0.006 per minute
- **Cost Estimation**: Based on video duration analysis

### Engagement Thresholds
- **Viral threshold**: 15% engagement rate
- **High engagement**: 5% engagement rate
- **Viral score calculation**: `min(engagement_rate * 2, 1.0)`
- **Trend momentum**: Rate of engagement growth over time

### Rate Limiting & Performance
- **Scraping delay**: 3 seconds between creators
- **API timeout**: 2 minutes per request
- **Batch processing**: Configurable batch sizes
- **Agent orchestration**: Parallel specialist analysis
- **Database optimization**: Indexed queries for large datasets

### Agent Orchestration Workflow
```
1. Content Collection → 2. Creator Categorization → 3. Smart Transcription
      ↓                         ↓                           ↓
4. Specialist Analysis → 5. Pattern Discovery → 6. Content Generation
      ↓                         ↓                           ↓
7. Cross-Category Insights → 8. Weekly Recommendations → 9. ROI Optimization
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Apify** for Instagram scraping capabilities
- **OpenAI** for GPT-4 analysis
- **Bootstrap** for the UI framework
- **SQLAlchemy** for database management

## 🐛 Support

If you encounter issues or have questions:
1. Check the GitHub Issues page
2. Create a new issue with detailed description
3. Include relevant logs and error messages

---

🤖 Generated with [Claude Code](https://claude.ai/code)

Co-Authored-By: Claude <noreply@anthropic.com>