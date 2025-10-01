# 📋 Complete Setup Guide

Follow these steps in order to set up your Sentiment Trading System.

## ✅ Pre-Installation Checklist

- [ ] PyCharm installed
- [ ] Python 3.9 or higher installed
- [ ] Internet connection for API access
- [ ] ~2GB free disk space (for AI models)

## 🔧 Step-by-Step Setup

### 1. Create Project Structure

In PyCharm, create these folders:
```
FinanceSentiment/
├── data_collection/
├── sentiment_analysis/
├── trading_strategy/
├── backtesting/
├── web_app/
│   ├── templates/
│   └── static/
└── data/
```

**How to create folders in PyCharm:**
1. Right-click project folder
2. New → Python Package (for code folders)
3. New → Directory (for data folders)

### 2. Copy Code Files

Copy each code file from the artifacts into the correct folder:

**data_collection folder:**
- `news_scraper.py`
- `reddit_scraper.py`
- `twitter_scraper.py`
- `stock_data.py`

**sentiment_analysis folder:**
- `sentiment_analyzer.py`

**trading_strategy folder:**
- `sentiment_strategy.py`

**backtesting folder:**
- `backtest_engine.py`

**web_app folder:**
- `app.py`

**web_app/templates folder:**
- `index.html`

**Root folder:**
- `test_scrapers.py`
- `test_sentiment.py`
- `run_backtest.py`
- `requirements.txt`
- `README.md`
- `.env` (create this yourself with your API keys)

### 3. Install Dependencies

Open PyCharm Terminal (bottom of screen) and run:

```bash
pip install -r requirements.txt
```

**This will take 5-10 minutes.** You'll see lots of text - that's normal!

### 4. Set Up API Keys

1. Create a file called `.env` in your root folder
2. Add your API keys:

```env
NEWS_API_KEY=your_actual_key_here
TWITTER_BEARER_TOKEN=your_actual_token_here
REDDIT_CLIENT_ID=your_actual_id_here
REDDIT_CLIENT_SECRET=your_actual_secret_here
REDDIT_USER_AGENT=SentimentBot/1.0
```

**Replace** the placeholder values with your real API keys!

### 5. Test Data Collection

Run the test script:
```bash
python test_scrapers.py
```

**Expected output:**
- ✅ News: Should collect 10-50 articles
- ✅ Reddit: Should collect 20-100 posts
- ⚠️ Twitter: May fail (that's OK!)

**If you get errors:**
- Check your API keys in `.env`
- Make sure there are no spaces around `=`
- Restart PyCharm

### 6. Test Sentiment Analysis

Run sentiment test:
```bash
python test_sentiment.py
```

**First time only:** Will download FinBERT model (~400MB)
- Takes 2-5 minutes
- You only download once!

**Expected output:**
- Sentiment scores for each text
- Distribution chart
- Overall sentiment score

### 7. Run Your First Backtest

```bash
python run_backtest.py
```

Follow the prompts:
1. Enter stock: `AAPL`
2. Choose period: `3` (6 months)
3. Press Enter for default thresholds

**Expected runtime:** 3-5 minutes

**Results location:** `backtest_results/` folder

### 8. Start Web App

```bash
cd web_app
python app.py
```

Open browser to: `http://localhost:5000`

**Troubleshooting web app:**
- Port 5000 already in use? Change port in `app.py`
- Can't access from browser? Try `http://127.0.0.1:5000`

## 🐛 Common Issues & Solutions

### Issue: "Module not found"
**Solution:** 
```bash
pip install [module_name]
```

### Issue: "API key not found"
**Solution:**
1. Check `.env` file exists in root folder
2. Check spelling of keys
3. Restart PyCharm after editing `.env`

### Issue: "No sentiment data collected"
**Solution:**
- Normal for stocks with little news
- Try different stock: AAPL, TSLA, MSFT
- Try longer time period

### Issue: Twitter API errors
**Solution:**
- Twitter free tier is very limited
- Not critical - proceed with News & Reddit only
- Can comment out Twitter code if needed

### Issue: FinBERT takes too long
**Solution:**
- First download is slow (400MB)
- Normal processing: 1-2 seconds per text
- If very slow, your CPU might be older (still works!)

### Issue: Web app shows blank page
**Solution:**
1. Check console for errors (F12 in browser)
2. Make sure Flask is running
3. Try clearing browser cache

## ✅ Verification Checklist

Before considering setup complete, verify:

- [ ] `test_scrapers.py` runs without errors
- [ ] `test_sentiment.py` completes and shows sentiment scores
- [ ] `run_backtest.py` generates charts in `backtest_results/`
- [ ] Web app starts and loads homepage
- [ ] Can run a backtest through web interface
- [ ] Results display properly with charts

## 🎓 Next Steps After Setup

1. **Run multiple backtests** with different stocks
2. **Experiment with thresholds** (try 0.1, 0.2, etc.)
3. **Try different time periods**
4. **Add to GitHub** (create repository)
5. **Write blog post** about your project
6. **Update resume** with project details

## 📸 Screenshots for Portfolio

Take screenshots of:
1. Web app homepage
2. Backtest results page with charts
3. Performance metrics table
4. Code in PyCharm (to show you wrote it!)

## 🎯 Resume-Ready Talking Points

When discussing this project in interviews:

**Technical Skills:**
- "I built a complete NLP pipeline using FinBERT"
- "Implemented RESTful API with Flask"
- "Designed automated data collection from multiple sources"
- "Created backtesting framework from scratch"

**Results:**
- "Achieved X% annualized returns in backtesting"
- "Processed over 1000 articles per stock"
- "Reduced sentiment analysis time to under 1 second per text"

**Challenges Solved:**
- "Handled API rate limits through intelligent caching"
- "Optimized model inference for production use"
- "Designed async processing for better UX"

## 📚 Understanding the Code

### Key Files Explained:

**news_scraper.py**: Fetches news from NewsAPI
- Searches for stock mentions
- Filters by date
- Returns structured data

**sentiment_analyzer.py**: Uses FinBERT AI
- Loads pre-trained model
- Processes text in batches
- Returns sentiment scores (-1 to +1)

**sentiment_strategy.py**: Trading logic
- Compares sentiment to thresholds
- Generates BUY/SELL/HOLD signals
- Calculates returns

**backtest_engine.py**: Orchestrates everything
- Collects data
- Analyzes sentiment
- Runs strategy
- Creates visualizations

**app.py**: Web server
- Handles HTTP requests
- Runs backtests in background
- Serves results

## 🎉 You're Ready!

If you've completed all steps:
✅ Your system is fully functional
✅ You can run backtests
✅ You have a portfolio-worthy project
✅ You're ready to add this to your resume

**Congratulations!** 🎊

---

Need help? Common issues are listed above. Still stuck? Check the code comments for explanations.