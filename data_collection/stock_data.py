"""
Stock Price Data Collector
Downloads historical stock prices from Yahoo Finance (free)
"""

import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
import os


class StockDataCollector:
    """Collects historical stock price data"""

    def __init__(self):
        """Initialize stock data collector"""
        print("✓ Stock data collector initialized")

    def get_stock_data(self, symbol, start_date=None, end_date=None, period='1y'):
        """
        Download historical stock data

        Args:
            symbol: Stock ticker (e.g., 'AAPL')
            start_date: Start date (YYYY-MM-DD) or None
            end_date: End date (YYYY-MM-DD) or None
            period: Time period if dates not specified ('1y', '6mo', '3mo', etc.)

        Returns:
            DataFrame with OHLCV data
        """
        print(f"\n📊 Downloading {symbol} stock data...")

        try:
            # Download data
            if start_date and end_date:
                stock = yf.Ticker(symbol)
                df = stock.history(start=start_date, end=end_date)
            else:
                stock = yf.Ticker(symbol)
                df = stock.history(period=period)

            if df.empty:
                print(f"⚠ No data found for {symbol}")
                return pd.DataFrame()

            # Reset index to make date a column
            df = df.reset_index()

            # FIX: Remove timezone info to avoid mixing tz-aware and tz-naive
            if 'Date' in df.columns:
                df['Date'] = pd.to_datetime(df['Date']).dt.tz_localize(None)
            elif 'date' in df.columns:
                df['date'] = pd.to_datetime(df['date']).dt.tz_localize(None)

            # Rename columns for consistency
            df.columns = [col.lower() for col in df.columns]

            # Add symbol column
            df['symbol'] = symbol

            # Calculate daily returns
            df['returns'] = df['close'].pct_change()

            # Calculate some technical indicators
            df['sma_20'] = df['close'].rolling(window=20).mean()  # 20-day moving average
            df['sma_50'] = df['close'].rolling(window=50).mean()  # 50-day moving average

            # Calculate volatility (20-day)
            df['volatility'] = df['returns'].rolling(window=20).std()

            print(f"✓ Downloaded {len(df)} days of data for {symbol}")
            print(f"  Date range: {df['date'].min()} to {df['date'].max()}")
            print(f"  Current price: ${df['close'].iloc[-1]:.2f}")

            return df

        except Exception as e:
            print(f"✗ Error downloading {symbol}: {str(e)}")
            return pd.DataFrame()

    def get_multiple_stocks(self, symbols, start_date=None, end_date=None, period='1y'):
        """
        Download data for multiple stocks

        Args:
            symbols: List of stock tickers
            start_date, end_date, period: Same as get_stock_data

        Returns:
            Combined DataFrame
        """
        all_data = []

        for symbol in symbols:
            df = self.get_stock_data(symbol, start_date, end_date, period)
            if not df.empty:
                all_data.append(df)

        if all_data:
            combined_df = pd.concat(all_data, ignore_index=True)
            print(f"\n✓ Total data points: {len(combined_df)}")
            return combined_df

        return pd.DataFrame()

    def get_stock_info(self, symbol):
        """
        Get company information

        Args:
            symbol: Stock ticker

        Returns:
            Dictionary with company info
        """
        try:
            stock = yf.Ticker(symbol)
            info = stock.info

            return {
                'symbol': symbol,
                'company': info.get('longName', 'N/A'),
                'sector': info.get('sector', 'N/A'),
                'industry': info.get('industry', 'N/A'),
                'market_cap': info.get('marketCap', 0),
                'description': info.get('longBusinessSummary', 'N/A')
            }
        except:
            return {'symbol': symbol, 'error': 'Could not fetch info'}

    def align_sentiment_with_prices(self, sentiment_df, price_df):
        """
        Merge sentiment data with stock prices by date
        This is crucial for backtesting!

        Args:
            sentiment_df: DataFrame with sentiment and date
            price_df: DataFrame with prices and date

        Returns:
            Merged DataFrame
        """
        print("\n🔗 Aligning sentiment with stock prices...")

        # Ensure both have date columns
        if 'date' not in sentiment_df.columns or 'date' not in price_df.columns:
            print("✗ Both DataFrames need 'date' column")
            return pd.DataFrame()

        # Convert to datetime
        sentiment_df['date'] = pd.to_datetime(sentiment_df['date']).dt.date
        price_df['date'] = pd.to_datetime(price_df['date']).dt.date

        # For sentiment, we typically use daily aggregated scores
        # Group sentiment by date
        daily_sentiment = sentiment_df.groupby('date').agg({
            'compound_score': 'mean',
            'positive_score': 'mean',
            'negative_score': 'mean',
            'sentiment': lambda x: x.value_counts().index[0] if len(x) > 0 else 'neutral'
        }).reset_index()

        daily_sentiment.columns = ['date', 'sentiment_compound', 'sentiment_positive',
                                   'sentiment_negative', 'sentiment_label']

        # Merge with price data
        merged_df = price_df.merge(daily_sentiment, on='date', how='left')

        # Forward fill sentiment (use previous day's sentiment if no news that day)
        merged_df[['sentiment_compound', 'sentiment_positive',
                   'sentiment_negative']] = merged_df[['sentiment_compound',
                                                       'sentiment_positive',
                                                       'sentiment_negative']].fillna(method='ffill')

        # Fill any remaining NaN with 0 (neutral)
        merged_df[['sentiment_compound', 'sentiment_positive',
                   'sentiment_negative']] = merged_df[['sentiment_compound',
                                                       'sentiment_positive',
                                                       'sentiment_negative']].fillna(0)

        merged_df['sentiment_label'] = merged_df['sentiment_label'].fillna('neutral')

        print(f"✓ Merged {len(merged_df)} days of data")
        print(f"  Days with sentiment data: {merged_df['sentiment_compound'].ne(0).sum()}")

        return merged_df

    def save_to_csv(self, df, filename='stock_data.csv'):
        """Save stock data to CSV"""
        filepath = os.path.join('data', filename)
        os.makedirs('data', exist_ok=True)

        df.to_csv(filepath, index=False)
        print(f"✓ Data saved to {filepath}")


# Example usage
if __name__ == "__main__":
    collector = StockDataCollector()

    # Test: Download Apple stock data for 6 months
    df = collector.get_stock_data('AAPL', period='6mo')

    if not df.empty:
        print("\n📊 Sample data:")
        print(df[['date', 'close', 'volume', 'returns']].head())

        # Save it
        collector.save_to_csv(df, 'AAPL_price_data.csv')

        # Get company info
        info = collector.get_stock_info('AAPL')
        print(f"\n🏢 Company: {info['company']}")
        print(f"📊 Sector: {info['sector']}")