"""
Test script to verify all data scrapers work
Run this to make sure your API keys are set up correctly
"""

from data_collection.news_scraper import NewsScraper
from data_collection.reddit_scraper import RedditScraper
from data_collection.twitter_scraper import TwitterScraper
import pandas as pd


def test_news():
    """Test news scraper"""
    print("\n" + "=" * 60)
    print("TESTING NEWS SCRAPER")
    print("=" * 60)

    try:
        scraper = NewsScraper()
        df = scraper.get_stock_news('AAPL', days_back=2)

        if not df.empty:
            print(f"\n✅ SUCCESS! Collected {len(df)} news articles")
            print("\nSample headlines:")
            for i, row in df.head(3).iterrows():
                print(f"  • {row['title']}")
            return df
        else:
            print("⚠ No news data collected")
            return None
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        return None


def test_reddit():
    """Test Reddit scraper"""
    print("\n" + "=" * 60)
    print("TESTING REDDIT SCRAPER")
    print("=" * 60)

    try:
        scraper = RedditScraper()
        df = scraper.get_multiple_subreddits('AAPL', limit=20)

        if not df.empty:
            print(f"\n✅ SUCCESS! Collected {len(df)} Reddit posts")
            print("\nSample posts:")
            for i, row in df.head(3).iterrows():
                print(f"  • [{row['subreddit']}] {row['title']}")
            return df
        else:
            print("⚠ No Reddit data collected")
            return None
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        return None


def test_twitter():
    """Test Twitter scraper"""
    print("\n" + "=" * 60)
    print("TESTING TWITTER SCRAPER")
    print("=" * 60)

    try:
        scraper = TwitterScraper()
        df = scraper.get_stock_tweets('AAPL', max_results=20)

        if not df.empty:
            print(f"\n✅ SUCCESS! Collected {len(df)} tweets")
            print("\nSample tweets:")
            for i, row in df.head(3).iterrows():
                print(f"  • {row['text'][:80]}...")
            return df
        else:
            print("⚠ No Twitter data collected")
            print("💡 This is common with free Twitter API - that's OK!")
            return None
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        print("💡 Twitter errors are common with free tier - that's OK!")
        return None


def main():
    """Run all tests"""
    print("\n🚀 STARTING DATA COLLECTION TESTS")
    print("This will test if your API keys work correctly\n")

    results = {
        'news': None,
        'reddit': None,
        'twitter': None
    }

    # Test each scraper
    results['news'] = test_news()
    results['reddit'] = test_reddit()
    results['twitter'] = test_twitter()

    # Summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)

    working = []
    not_working = []

    for source, data in results.items():
        if data is not None and not data.empty:
            working.append(source)
        else:
            not_working.append(source)

    print(f"\n✅ Working: {', '.join(working) if working else 'None'}")
    if not_working:
        print(f"❌ Not working: {', '.join(not_working)}")
        print("\n💡 Don't worry if Twitter doesn't work - it's limited on free tier")
        print("   You can proceed with News and Reddit!")

    # Save combined data if we got anything
    if any(d is not None and not d.empty for d in results.values()):
        print("\n📁 Saving test data...")

        for source, data in results.items():
            if data is not None and not data.empty:
                filename = f'data/test_{source}_data.csv'
                data.to_csv(filename, index=False)
                print(f"  ✓ Saved {filename}")

    print("\n✨ Testing complete! You can now move to sentiment analysis.")


if __name__ == "__main__":
    main()