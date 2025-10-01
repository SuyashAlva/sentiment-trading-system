"""
Twitter/X Scraper for Financial Tweets
Collects tweets mentioning stocks, $cashtags, etc.
"""

import os
import pandas as pd
import tweepy
from datetime import datetime, timedelta
from dotenv import load_dotenv

load_dotenv()


class TwitterScraper:
    """Collects tweets about stocks"""

    def __init__(self):
        """Initialize Twitter API connection"""
        bearer_token = os.getenv('TWITTER_BEARER_TOKEN')

        if not bearer_token:
            raise ValueError("TWITTER_BEARER_TOKEN missing! Check .env file")

        self.client = tweepy.Client(bearer_token=bearer_token)
        print("✓ Twitter scraper initialized successfully")

    def get_stock_tweets(self, stock_symbol, max_results=100):
        """
        Get recent tweets about a stock

        Args:
            stock_symbol: Stock ticker (e.g., 'AAPL')
            max_results: Number of tweets (10-100 for free tier)

        Returns:
            DataFrame with tweets
        """
        print(f"\n🐦 Fetching tweets for {stock_symbol}...")

        tweets_data = []

        try:
            # Search query - Twitter uses $SYMBOL for stocks
            query = f"${stock_symbol} OR {stock_symbol}"

            # Add filters to get quality tweets
            query += " -is:retweet lang:en"  # No retweets, English only

            # Calculate time range (last 7 days - free tier limit)
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(days=7)

            # Search tweets
            tweets = self.client.search_recent_tweets(
                query=query,
                max_results=max_results,
                tweet_fields=['created_at', 'public_metrics', 'text'],
                start_time=start_time,
                end_time=end_time
            )

            if tweets.data:
                for tweet in tweets.data:
                    tweets_data.append({
                        'date': tweet.created_at,
                        'text': tweet.text,
                        'likes': tweet.public_metrics['like_count'],
                        'retweets': tweet.public_metrics['retweet_count'],
                        'replies': tweet.public_metrics['reply_count'],
                        'stock': stock_symbol
                    })

                print(f"✓ Found {len(tweets_data)} tweets for {stock_symbol}")
            else:
                print(f"⚠ No tweets found for {stock_symbol}")

        except tweepy.TweepyException as e:
            print(f"✗ Twitter API Error: {str(e)}")
            print("💡 Tip: Free Twitter API has limitations. Consider upgrading or using alternative sources.")
        except Exception as e:
            print(f"✗ Error: {str(e)}")

        return pd.DataFrame(tweets_data)

    def get_multiple_stocks_tweets(self, stock_list, max_results=100):
        """
        Get tweets for multiple stocks

        Args:
            stock_list: List of stock tickers
            max_results: Tweets per stock
        """
        all_tweets = []

        for stock in stock_list:
            tweets = self.get_stock_tweets(stock, max_results)
            all_tweets.append(tweets)

        if all_tweets:
            combined_df = pd.concat(all_tweets, ignore_index=True)

            if not combined_df.empty:
                combined_df = combined_df.sort_values('date', ascending=False)
                print(f"\n✓ Total tweets collected: {len(combined_df)}")

            return combined_df

        return pd.DataFrame()

    def get_tweets_from_influencers(self, usernames, stock_symbol):
        """
        Get tweets from specific financial influencers

        Args:
            usernames: List of Twitter handles (without @)
            stock_symbol: Stock to filter for
        """
        print(f"\n👥 Fetching tweets from influencers about {stock_symbol}...")

        tweets_data = []

        for username in usernames:
            try:
                # Get user ID
                user = self.client.get_user(username=username)

                if user.data:
                    user_id = user.data.id

                    # Get their tweets
                    tweets = self.client.get_users_tweets(
                        id=user_id,
                        max_results=10,
                        tweet_fields=['created_at', 'public_metrics']
                    )

                    if tweets.data:
                        for tweet in tweets.data:
                            # Check if tweet mentions the stock
                            if stock_symbol.upper() in tweet.text.upper():
                                tweets_data.append({
                                    'date': tweet.created_at,
                                    'text': tweet.text,
                                    'author': username,
                                    'likes': tweet.public_metrics['like_count'],
                                    'retweets': tweet.public_metrics['retweet_count'],
                                    'stock': stock_symbol
                                })

            except Exception as e:
                print(f"✗ Error fetching from @{username}: {str(e)}")

        print(f"✓ Found {len(tweets_data)} influencer tweets")
        return pd.DataFrame(tweets_data)

    def save_to_csv(self, df, filename='twitter_data.csv'):
        """Save Twitter data to CSV"""
        filepath = os.path.join('data', filename)
        os.makedirs('data', exist_ok=True)

        df.to_csv(filepath, index=False)
        print(f"✓ Data saved to {filepath}")


# Example usage (for testing)
if __name__ == "__main__":
    scraper = TwitterScraper()

    # Test with a stock
    tweets_df = scraper.get_stock_tweets('AAPL', max_results=50)

    if not tweets_df.empty:
        print("\n📊 Sample tweets:")
        print(tweets_df[['date', 'text', 'likes']].head())

        scraper.save_to_csv(tweets_df, 'test_twitter.csv')

    print("\n⚠ Note: Twitter's free API has limitations.")
    print("If you get errors, it's normal - proceed to next steps!")