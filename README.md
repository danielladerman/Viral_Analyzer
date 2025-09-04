# Viral Content Analyzer

A sophisticated database-driven system for analyzing viral content patterns on Instagram. This tool helps content creators and marketers identify what makes content go viral by scraping Instagram posts, analyzing engagement patterns, and generating AI-powered content recommendations.

## 🚀 Features

### 📊 Instagram Scraping
- **Database-driven scraping** using Apify Instagram Scraper
- **Bulk creator processing** with rate limiting
- **Real-time engagement metrics** calculation
- **Viral detection** with configurable thresholds

### 🔍 Pattern Analysis
- **Cross-creator analysis** to identify viral patterns
- **AI-powered insights** using GPT-4
- **Content categorization** and trend detection
- **Engagement rate analysis** and benchmarking

### 🎯 Script Generation
- **AI-generated viral scripts** based on analyzed patterns
- **Niche-specific recommendations** 
- **Style preference matching**
- **Confidence scoring** for generated content

### 🌐 Web Interface
- **Modern Bootstrap 5 UI** with responsive design
- **Real-time data visualization** 
- **Advanced filtering and sorting**
- **CSV export functionality**
- **Creator management** with deletion capabilities

## 🏗️ Architecture

### Database Schema
- **Creators**: User profiles and metadata
- **Posts**: Content data with engagement metrics
- **Patterns**: Identified viral content patterns
- **Script Generations**: AI-generated content recommendations

### Core Components
- **DatabaseInstagramScraper**: Handles Instagram data collection
- **DatabasePatternAnalyzer**: Identifies viral patterns
- **DatabaseScriptGenerator**: Creates AI-powered recommendations
- **Flask Web UI**: Interactive dashboard and management interface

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
│   └── db_script_generator.py # Database script generator
├── web_ui/
│   ├── app.py             # Flask web application
│   ├── templates/         # HTML templates
│   │   ├── base.html      # Base template
│   │   ├── index.html     # Dashboard
│   │   ├── scrape.html    # Data collection interface
│   │   ├── analyze.html   # Pattern analysis interface
│   │   ├── generate.html  # Script generation interface
│   │   ├── posts.html     # Posts management interface
│   │   └── database.html  # Database overview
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

### 1. Scraping Content
- Navigate to "Scrape Data" page
- Enter Instagram creator username
- Set number of posts to scrape
- Specify creator niche
- Click "Start Scraping"

### 2. Analyzing Patterns
- Go to "Analyze Patterns" page
- Set minimum posts per creator
- Run cross-creator analysis
- View identified viral patterns

### 3. Generating Scripts
- Access "Generate Scripts" page
- Enter your content idea
- Select target niche
- Choose style preference
- Generate AI-powered recommendations

### 4. Managing Data
- View all creators and posts in "Database" page
- Delete empty creators
- Monitor scraping status
- Export data to CSV

## 🔧 Configuration

### Engagement Thresholds
- **Viral threshold**: 15% engagement rate
- **High engagement**: 5% engagement rate
- **Viral score calculation**: `min(engagement_rate * 2, 1.0)`

### Rate Limiting
- **Scraping delay**: 3 seconds between creators
- **API timeout**: 2 minutes per request
- **Batch processing**: Configurable batch sizes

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