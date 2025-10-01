"""
Reddit Scraper for Financial Discussions
Collects posts from r/wallstreetbets, r/stocks, r/investing
"""

import os
import pandas as pd
import praw
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()


class RedditScraper:
    """Collects posts from finance-related subreddits"""

    def __init__(self):
        """Initialize Reddit API connection"""
        client_id = os.getenv('REDDIT_CLIENT_ID')
        client_secret = os.getenv('REDDIT_CLIENT_SECRET')
        user_agent = os.getenv('REDDIT_USER_AGENT')

        if not all([client_id, client_secret, user_agent]):
            raise ValueError("Reddit API credentials missing! Check .env file")

        self.reddit = praw.Reddit(
            client_id=client_id,
            client_secret=client_secret,
            user_agent=user_agent
        )

        print("✓ Reddit scraper initialized successfully")

    def get_subreddit_posts(self, subreddit_name, stock_symbol, limit=100):
        """
        Get posts mentioning a stock from a subreddit

        Args:
            subreddit_name: Name of subreddit (e.g., 'wallstreetbets')
            stock_symbol: Stock ticker to search for
            limit: Maximum number of posts to fetch

        Returns:
            DataFrame with posts
        """
        print(f"\n🔍 Searching r/{subreddit_name} for {stock_symbol}...")

        posts_data = []

        try:
            subreddit = self.reddit.subreddit(subreddit_name)

            # Search for posts mentioning the stock
            for post in subreddit.search(stock_symbol, limit=limit, sort='new'):
                posts_data.append({
                    'date': datetime.fromtimestamp(post.created_utc),
                    'title': post.title,
                    'text': post.selftext,
                    'score': post.score,  # Upvotes - downvotes
                    'num_comments': post.num_comments,
                    'subreddit': subreddit_name,
                    'stock': stock_symbol,
                    'url': f"https://reddit.com{post.permalink}"
                })

            print(f"✓ Found {len(posts_data)} posts in r/{subreddit_name}")

        except Exception as e:
            print(f"✗ Error fetching from r/{subreddit_name}: {str(e)}")

        return pd.DataFrame(posts_data)

    def get_multiple_subreddits(self, stock_symbol, subreddits=None, limit=100):
        """
        Get posts from multiple finance subreddits

        Args:
            stock_symbol: Stock ticker to search for
            subreddits: List of subreddit names (defaults to popular finance subs)
            limit: Posts per subreddit

        Returns:
            Combined DataFrame
        """
        if subreddits is None:
            # Default finance subreddits
            subreddits = ['wallstreetbets', 'stocks', 'investing', 'StockMarket']

        all_posts = []

        for sub in subreddits:
            posts = self.get_subreddit_posts(sub, stock_symbol, limit)
            all_posts.append(posts)

        # Combine all DataFrames
        if all_posts:
            combined_df = pd.concat(all_posts, ignore_index=True)

            if not combined_df.empty:
                # Sort by date
                combined_df = combined_df.sort_values('date', ascending=False)
                print(f"\n✓ Total Reddit posts: {len(combined_df)}")

            return combined_df

        return pd.DataFrame()

    def get_hot_stocks_discussions(self, subreddit_name='wallstreetbets', limit=50):
        """
        Get trending posts from a subreddit (good for discovering discussed stocks)

        Args:
            subreddit_name: Subreddit to check
            limit: Number of hot posts to fetch
        """
        print(f"\n🔥 Getting hot posts from r/{subreddit_name}...")

        posts_data = []

        try:
            subreddit = self.reddit.subreddit(subreddit_name)

            for post in subreddit.hot(limit=limit):
                posts_data.append({
                    'date': datetime.fromtimestamp(post.created_utc),
                    'title': post.title,
                    'text': post.selftext,
                    'score': post.score,
                    'num_comments': post.num_comments,
                    'subreddit': subreddit_name
                })

            print(f"✓ Collected {len(posts_data)} hot posts")

        except Exception as e:
            print(f"✗ Error: {str(e)}")

        return pd.DataFrame(posts_data)

    def save_to_csv(self, df, filename='reddit_data.csv'):
        """Save Reddit data to CSV"""
        filepath = os.path.join('data', filename)
        os.makedirs('data', exist_ok=True)

        df.to_csv(filepath, index=False)
        print(f"✓ Data saved to {filepath}")


# Example usage (for testing)
if __name__ == "__main__":
    scraper = RedditScraper()

    # Get posts about Tesla
    reddit_df = scraper.get_multiple_subreddits('TSLA', limit=50)

    if not reddit_df.empty:
        print("\n📊 Sample posts:")
        print(reddit_df[['date', 'subreddit', 'title', 'score']].head())

        scraper.save_to_csv(reddit_df, 'test_reddit.csv')