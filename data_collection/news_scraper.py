"""
News Scraper for Financial Headlines
This collects news articles about stocks from NewsAPI
"""

import os
from datetime import datetime, timedelta
import pandas as pd
from newsapi import NewsApiClient
from dotenv import load_dotenv
import time

# Load environment variables from .env file
load_dotenv()


class NewsScraper:
    """Collects financial news headlines"""

    def __init__(self):
        """Initialize the news scraper with API key"""
        api_key = os.getenv('NEWS_API_KEY')
        if not api_key:
            raise ValueError("NEWS_API_KEY not found! Check your .env file")

        self.newsapi = NewsApiClient(api_key=api_key)
        print("✓ News scraper initialized successfully")

    def get_stock_news(self, stock_symbol, days_back=7):
        """
        Get news articles for a specific stock

        Args:
            stock_symbol: Stock ticker (e.g., 'AAPL', 'TSLA')
            days_back: How many days of news to fetch

        Returns:
            DataFrame with news articles
        """
        print(f"\n📰 Fetching news for {stock_symbol}...")

        # Calculate date range
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)

        # Convert to string format required by API
        from_date = start_date.strftime('%Y-%m-%d')
        to_date = end_date.strftime('%Y-%m-%d')

        all_articles = []

        try:
            # Search for stock-related news
            # We use the company name and ticker
            query = f'{stock_symbol}'

            response = self.newsapi.get_everything(
                q=query,
                from_param=from_date,
                to=to_date,
                language='en',
                sort_by='publishedAt',
                page_size=100  # Max articles per request
            )

            # Extract article data
            articles = response.get('articles', [])

            for article in articles:
                all_articles.append({
                    'date': article['publishedAt'],
                    'source': article['source']['name'],
                    'title': article['title'],
                    'description': article.get('description', ''),
                    'content': article.get('content', ''),
                    'url': article['url'],
                    'stock': stock_symbol
                })

            print(f"✓ Found {len(all_articles)} articles for {stock_symbol}")

        except Exception as e:
            print(f"✗ Error fetching news: {str(e)}")
            return pd.DataFrame()

        # Convert to DataFrame
        df = pd.DataFrame(all_articles)

        if not df.empty:
            # Convert date to datetime
            df['date'] = pd.to_datetime(df['date'])
            # Sort by date
            df = df.sort_values('date', ascending=False)

        return df

    def get_multiple_stocks_news(self, stock_list, days_back=7):
        """
        Get news for multiple stocks

        Args:
            stock_list: List of stock tickers ['AAPL', 'MSFT', 'GOOGL']
            days_back: How many days of news to fetch

        Returns:
            Combined DataFrame with all news
        """
        all_news = []

        for stock in stock_list:
            # Get news for this stock
            stock_news = self.get_stock_news(stock, days_back)
            all_news.append(stock_news)

            # Pause to avoid API rate limits (NewsAPI has limits)
            time.sleep(1)

        # Combine all DataFrames
        if all_news:
            combined_df = pd.concat(all_news, ignore_index=True)
            print(f"\n✓ Total articles collected: {len(combined_df)}")
            return combined_df

        return pd.DataFrame()

    def save_to_csv(self, df, filename='news_data.csv'):
        """Save news data to CSV file"""
        filepath = os.path.join('data', filename)

        # Create data folder if it doesn't exist
        os.makedirs('data', exist_ok=True)

        df.to_csv(filepath, index=False)
        print(f"✓ Data saved to {filepath}")


# Example usage (for testing)
if __name__ == "__main__":
    # Test the scraper
    scraper = NewsScraper()

    # Example: Get news for Apple stock
    news_df = scraper.get_stock_news('AAPL', days_back=3)

    if not news_df.empty:
        print("\n📊 Sample of collected news:")
        print(news_df[['date', 'title']].head())

        # Save to file
        scraper.save_to_csv(news_df, 'test_news.csv')
    else:
        print("No news data collected")