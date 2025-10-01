"""
Test sentiment analysis on collected data
This combines data collection with sentiment analysis
"""

import pandas as pd
from data_collection.news_scraper import NewsScraper
from data_collection.reddit_scraper import RedditScraper
from sentiment_analysis.sentiment_analyzer import SentimentAnalyzer
import os


def analyze_news_sentiment(stock='AAPL', days=3):
    """Collect news and analyze sentiment"""
    print("\n" + "=" * 60)
    print(f"ANALYZING NEWS SENTIMENT FOR {stock}")
    print("=" * 60)

    # Collect news
    scraper = NewsScraper()
    news_df = scraper.get_stock_news(stock, days_back=days)

    if news_df.empty:
        print("⚠ No news data to analyze")
        return None

    # Analyze sentiment
    analyzer = SentimentAnalyzer()

    # For news, combine title and description
    news_df['combined_text'] = news_df['title'] + " " + news_df['description'].fillna('')
    news_df = analyzer.analyze_dataframe(news_df, text_column='combined_text')

    return news_df


def analyze_reddit_sentiment(stock='AAPL'):
    """Collect Reddit posts and analyze sentiment"""
    print("\n" + "=" * 60)
    print(f"ANALYZING REDDIT SENTIMENT FOR {stock}")
    print("=" * 60)

    # Collect Reddit posts
    scraper = RedditScraper()
    reddit_df = scraper.get_multiple_subreddits(stock, limit=30)

    if reddit_df.empty:
        print("⚠ No Reddit data to analyze")
        return None

    # Analyze sentiment
    analyzer = SentimentAnalyzer()

    # For Reddit, combine title and text
    reddit_df['combined_text'] = reddit_df['title'] + " " + reddit_df['text'].fillna('')
    reddit_df = analyzer.analyze_dataframe(reddit_df, text_column='combined_text')

    return reddit_df


def create_sentiment_summary(news_df, reddit_df, stock):
    """Create a summary of sentiment across all sources"""
    print("\n" + "=" * 60)
    print(f"SENTIMENT SUMMARY FOR {stock}")
    print("=" * 60)

    summaries = []

    if news_df is not None and not news_df.empty:
        news_summary = {
            'source': 'News',
            'count': len(news_df),
            'avg_compound': news_df['compound_score'].mean(),
            'positive_pct': (news_df['sentiment'] == 'positive').sum() / len(news_df) * 100,
            'negative_pct': (news_df['sentiment'] == 'negative').sum() / len(news_df) * 100
        }
        summaries.append(news_summary)

    if reddit_df is not None and not reddit_df.empty:
        reddit_summary = {
            'source': 'Reddit',
            'count': len(reddit_df),
            'avg_compound': reddit_df['compound_score'].mean(),
            'positive_pct': (reddit_df['sentiment'] == 'positive').sum() / len(reddit_df) * 100,
            'negative_pct': (reddit_df['sentiment'] == 'negative').sum() / len(reddit_df) * 100
        }
        summaries.append(reddit_summary)

    if summaries:
        summary_df = pd.DataFrame(summaries)
        print("\n📊 Summary by Source:")
        print(summary_df.to_string(index=False))

        # Overall sentiment
        if news_df is not None and reddit_df is not None:
            all_data = pd.concat([news_df, reddit_df])
        elif news_df is not None:
            all_data = news_df
        else:
            all_data = reddit_df

        overall_compound = all_data['compound_score'].mean()

        print(f"\n🎯 OVERALL SENTIMENT SCORE: {overall_compound:.3f}")

        if overall_compound > 0.1:
            signal = "📈 BULLISH (Positive sentiment)"
        elif overall_compound < -0.1:
            signal = "📉 BEARISH (Negative sentiment)"
        else:
            signal = "➡️ NEUTRAL (Mixed sentiment)"

        print(f"💡 Trading Signal: {signal}")

        return summary_df, overall_compound

    return None, None


def save_results(news_df, reddit_df, stock):
    """Save analyzed data"""
    os.makedirs('data/analyzed', exist_ok=True)

    if news_df is not None and not news_df.empty:
        filepath = f'data/analyzed/{stock}_news_sentiment.csv'
        news_df.to_csv(filepath, index=False)
        print(f"\n✓ Saved news analysis to {filepath}")

    if reddit_df is not None and not reddit_df.empty:
        filepath = f'data/analyzed/{stock}_reddit_sentiment.csv'
        reddit_df.to_csv(filepath, index=False)
        print(f"✓ Saved Reddit analysis to {filepath}")


def main():
    """Main testing function"""
    print("\n🚀 STARTING SENTIMENT ANALYSIS TEST")
    print("This will collect data and analyze sentiment\n")

    # Choose a stock to analyze
    stock_symbol = 'AAPL'  # Change this to test different stocks

    # Analyze news sentiment
    news_df = analyze_news_sentiment(stock_symbol, days=3)

    # Analyze Reddit sentiment
    reddit_df = analyze_reddit_sentiment(stock_symbol)

    # Create summary
    if news_df is not None or reddit_df is not None:
        create_sentiment_summary(news_df, reddit_df, stock_symbol)

        # Save results
        save_results(news_df, reddit_df, stock_symbol)

        print("\n✨ Analysis complete! Check the 'data/analyzed' folder for results.")
    else:
        print("\n⚠ No data was collected. Check your API keys and try again.")


if __name__ == "__main__":
    main()