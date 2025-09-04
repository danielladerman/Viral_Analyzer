# Quick Start Guide

## 🚀 Get Up and Running in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 2: Set Up API Keys
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your API keys:
   ```
   APIFY_TOKEN=your-apify-token-here
   OPENAI_API_KEY=your-openai-api-key-here
   ```

### Step 3: Test the Setup
```bash
python3 test_setup.py
```

### Step 4: Run the Pipeline
```bash
python3 main.py
```

## 🔑 Getting API Keys

### Apify Token
1. Go to https://console.apify.com/
2. Sign up for free account
3. Go to Settings > Integrations
4. Copy your API token

### OpenAI API Key
1. Go to https://platform.openai.com/
2. Sign up/login to your account
3. Go to API Keys section
4. Create new secret key

## 📊 What You'll Get

After running the pipeline, check the `output/` folder for:

- **Scripts**: 5 ready-to-use viral scripts
- **Patterns**: Analysis of what makes content go viral
- **Reports**: Complete pipeline execution summary

## ⚡ MVP Mode (Recommended for First Run)

The system runs in MVP mode by default:
- Uses sample data instead of real scraping (faster, no API costs)
- Uses sample transcripts instead of real video processing
- Still generates real analysis and scripts using GPT-4

Perfect for testing and getting immediate results!

## 🎬 Expected Results

- **Execution Time**: 2-3 minutes in MVP mode
- **Scripts Generated**: 5 optimized scripts
- **Analysis Depth**: Hook types, psychological triggers, engagement patterns
- **Success Rate**: 95%+ with sample data

## 🔧 Troubleshooting

**Import Errors**: Run `pip install -r requirements.txt`
**API Key Errors**: Check your `.env` file setup
**Permission Errors**: Make sure you have write permissions in the directory

Ready to create viral content? Run `python3 main.py` and let the AI do the work!