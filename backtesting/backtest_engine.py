"""
Complete Backtesting Engine
Tests the sentiment trading strategy on historical data
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import os

# Import our modules
import sys

sys.path.append('..')

from data_collection.news_scraper import NewsScraper
from data_collection.reddit_scraper import RedditScraper
from data_collection.stock_data import StockDataCollector
from sentiment_analysis.sentiment_analyzer import SentimentAnalyzer
from trading_strategy.sentiment_strategy import SentimentTradingStrategy


class BacktestEngine:
    """
    Complete backtesting engine that:
    1. Collects data (news, reddit, prices)
    2. Analyzes sentiment
    3. Generates trading signals
    4. Calculates performance
    5. Creates visualizations
    """

    def __init__(self, stock_symbol, start_date=None, end_date=None, period='6mo'):
        """
        Initialize backtest

        Args:
            stock_symbol: Stock ticker to test
            start_date: Start date (YYYY-MM-DD)
            end_date: End date (YYYY-MM-DD)
            period: Period if dates not specified
        """
        self.symbol = stock_symbol
        self.start_date = start_date
        self.end_date = end_date
        self.period = period

        print(f"\n{'=' * 60}")
        print(f"🚀 INITIALIZING BACKTEST FOR {stock_symbol}")
        print(f"{'=' * 60}")

    def collect_all_data(self):
        """Step 1: Collect all necessary data"""
        print("\n📊 STEP 1: Collecting Data")
        print("-" * 60)

        # Calculate days to look back
        if self.start_date:
            start = pd.to_datetime(self.start_date)
            days_back = (datetime.now() - start).days
        else:
            # Map period to days
            period_map = {'1mo': 30, '3mo': 90, '6mo': 180, '1y': 365}
            days_back = period_map.get(self.period, 180)

        # Collect news
        print("\n1️⃣ Collecting news...")
        news_scraper = NewsScraper()
        self.news_df = news_scraper.get_stock_news(self.symbol, days_back=days_back)

        # Collect Reddit data
        print("\n2️⃣ Collecting Reddit discussions...")
        reddit_scraper = RedditScraper()
        self.reddit_df = reddit_scraper.get_multiple_subreddits(self.symbol, limit=100)

        # Collect stock prices
        print("\n3️⃣ Collecting stock prices...")
        stock_collector = StockDataCollector()
        self.price_df = stock_collector.get_stock_data(
            self.symbol,
            start_date=self.start_date,
            end_date=self.end_date,
            period=self.period
        )

        # Check if we have data
        has_news = not self.news_df.empty
        has_reddit = not self.reddit_df.empty
        has_prices = not self.price_df.empty

        print(f"\n✓ Data Collection Summary:")
        print(f"  News articles: {len(self.news_df) if has_news else 0}")
        print(f"  Reddit posts: {len(self.reddit_df) if has_reddit else 0}")
        print(f"  Price data points: {len(self.price_df) if has_prices else 0}")

        if not has_prices:
            raise ValueError("❌ No price data! Cannot run backtest.")

        if not has_news and not has_reddit:
            print("\n⚠️ WARNING: No sentiment data collected!")
            print("Backtest will use neutral sentiment (may not be meaningful)")

        return has_news or has_reddit

    def analyze_sentiment(self):
        """Step 2: Analyze sentiment of collected text"""
        print("\n🤖 STEP 2: Analyzing Sentiment")
        print("-" * 60)

        analyzer = SentimentAnalyzer()

        # Analyze news
        if not self.news_df.empty:
            print("\n1️⃣ Analyzing news sentiment...")
            self.news_df['combined_text'] = (
                    self.news_df['title'] + " " +
                    self.news_df['description'].fillna('')
            )
            self.news_df = analyzer.analyze_dataframe(
                self.news_df,
                text_column='combined_text'
            )

        # Analyze Reddit
        if not self.reddit_df.empty:
            print("\n2️⃣ Analyzing Reddit sentiment...")
            self.reddit_df['combined_text'] = (
                    self.reddit_df['title'] + " " +
                    self.reddit_df['text'].fillna('')
            )
            self.reddit_df = analyzer.analyze_dataframe(
                self.reddit_df,
                text_column='combined_text'
            )

    def merge_data(self):
        """Step 3: Merge sentiment with price data"""
        print("\n🔗 STEP 3: Merging Data")
        print("-" * 60)

        # Combine news and Reddit sentiment
        sentiment_dfs = []

        if not self.news_df.empty:
            # Make a copy and ensure proper date handling
            news_copy = self.news_df[['date', 'compound_score']].copy()
            news_copy['date'] = pd.to_datetime(news_copy['date']).dt.tz_localize(None)
            sentiment_dfs.append(news_copy)

        if not self.reddit_df.empty:
            # Make a copy and ensure proper date handling
            reddit_copy = self.reddit_df[['date', 'compound_score']].copy()
            reddit_copy['date'] = pd.to_datetime(reddit_copy['date']).dt.tz_localize(None)
            sentiment_dfs.append(reddit_copy)

        if sentiment_dfs:
            # Combine all sentiment data
            combined_sentiment = pd.concat(sentiment_dfs, ignore_index=True)

            # Convert to date only (no time)
            combined_sentiment['date'] = combined_sentiment['date'].dt.date

            # Calculate daily average sentiment
            daily_sentiment = combined_sentiment.groupby('date').agg({
                'compound_score': 'mean'
            }).reset_index()

            daily_sentiment.columns = ['date', 'sentiment_compound']
        else:
            # Create neutral sentiment if no data
            price_dates = pd.to_datetime(self.price_df['date']).dt.tz_localize(None).dt.date
            daily_sentiment = pd.DataFrame({
                'date': price_dates,
                'sentiment_compound': 0.0
            })

        # Merge with price data
        self.price_df['date'] = pd.to_datetime(self.price_df['date']).dt.tz_localize(None).dt.date

        self.merged_df = self.price_df.merge(
            daily_sentiment,
            on='date',
            how='left'
        )

        # Forward fill sentiment (carry forward when no news) - FIXED SYNTAX
        self.merged_df['sentiment_compound'] = self.merged_df['sentiment_compound'].ffill()
        self.merged_df['sentiment_compound'] = self.merged_df['sentiment_compound'].fillna(0)

        print(f"✓ Merged dataset: {len(self.merged_df)} days")
        print(f"  Days with sentiment data: {(self.merged_df['sentiment_compound'] != 0).sum()}")

    def run_strategy(self, buy_threshold=0.15, sell_threshold=-0.15):
        """Step 4: Run trading strategy"""
        print("\n📈 STEP 4: Running Trading Strategy")
        print("-" * 60)

        self.strategy = SentimentTradingStrategy(buy_threshold, sell_threshold)

        # Generate signals
        self.merged_df = self.strategy.generate_signals(self.merged_df)
        self.merged_df = self.strategy.add_position_column(self.merged_df)
        self.merged_df = self.strategy.calculate_strategy_returns(self.merged_df)

        # Calculate performance metrics
        self.metrics = self.strategy.get_performance_metrics(self.merged_df)

        return self.metrics

    def create_visualizations(self, save_dir='backtest_results'):
        """Step 5: Create visualizations"""
        print("\n📊 STEP 5: Creating Visualizations")
        print("-" * 60)

        os.makedirs(save_dir, exist_ok=True)

        # Set style
        sns.set_style("whitegrid")

        # 1. Cumulative Returns Chart
        fig, axes = plt.subplots(3, 1, figsize=(14, 12))

        # Plot 1: Cumulative Returns
        ax1 = axes[0]
        ax1.plot(self.merged_df['date'],
                 self.merged_df['cumulative_strategy_returns'] * 100,
                 label='Strategy Returns', linewidth=2, color='#2E86AB')
        ax1.plot(self.merged_df['date'],
                 self.merged_df['cumulative_returns'] * 100,
                 label='Buy & Hold Returns', linewidth=2, color='#A23B72', linestyle='--')
        ax1.set_title(f'{self.symbol} - Cumulative Returns', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('Returns (%)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Plot 2: Sentiment Over Time
        ax2 = axes[1]
        colors = ['red' if x < 0 else 'green' for x in self.merged_df['sentiment_compound']]
        ax2.bar(self.merged_df['date'], self.merged_df['sentiment_compound'],
                color=colors, alpha=0.6, width=1)
        ax2.axhline(y=self.strategy.buy_threshold, color='green', linestyle='--',
                    label=f'Buy Threshold ({self.strategy.buy_threshold})')
        ax2.axhline(y=self.strategy.sell_threshold, color='red', linestyle='--',
                    label=f'Sell Threshold ({self.strategy.sell_threshold})')
        ax2.set_title('Sentiment Score Over Time', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Date')
        ax2.set_ylabel('Compound Sentiment')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # Plot 3: Stock Price with Buy/Sell Signals
        ax3 = axes[2]
        ax3.plot(self.merged_df['date'], self.merged_df['close'],
                 label='Stock Price', linewidth=2, color='black', alpha=0.7)

        # Mark buy signals
        buy_signals = self.merged_df[self.merged_df['signal'] == 1]
        ax3.scatter(buy_signals['date'], buy_signals['close'],
                    color='green', marker='^', s=100, label='Buy Signal', zorder=5)

        # Mark sell signals
        sell_signals = self.merged_df[self.merged_df['signal'] == -1]
        ax3.scatter(sell_signals['date'], sell_signals['close'],
                    color='red', marker='v', s=100, label='Sell Signal', zorder=5)

        ax3.set_title(f'{self.symbol} Price with Trading Signals', fontsize=14, fontweight='bold')
        ax3.set_xlabel('Date')
        ax3.set_ylabel('Price ($)')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()
        filepath = os.path.join(save_dir, f'{self.symbol}_backtest_charts.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved charts to {filepath}")
        plt.close()

        # 2. Performance Metrics Table (as image)
        self._create_metrics_table(save_dir)

        print(f"\n✓ All visualizations saved to '{save_dir}/' folder")

    def _create_metrics_table(self, save_dir):
        """Create a nice table of performance metrics"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.axis('tight')
        ax.axis('off')

        # Prepare data for table
        metrics_data = [
            ['Metric', 'Strategy', 'Market'],
            ['Total Return', f"{self.metrics['Total Strategy Return (%)']:.2f}%",
             f"{self.metrics['Total Market Return (%)']:.2f}%"],
            ['Annualized Return', f"{self.metrics['Annualized Strategy Return (%)']:.2f}%",
             f"{self.metrics['Annualized Market Return (%)']:.2f}%"],
            ['Volatility', f"{self.metrics['Strategy Volatility (%)']:.2f}%",
             f"{self.metrics['Market Volatility (%)']:.2f}%"],
            ['Sharpe Ratio', f"{self.metrics['Sharpe Ratio (Strategy)']:.2f}",
             f"{self.metrics['Sharpe Ratio (Market)']:.2f}"],
            ['Max Drawdown', f"{self.metrics['Maximum Drawdown (%)']:.2f}%", 'N/A'],
            ['Win Rate', f"{self.metrics['Win Rate (%)']:.2f}%", 'N/A'],
            ['Number of Trades', f"{int(self.metrics['Number of Trades'])}", 'N/A']
        ]

        table = ax.table(cellText=metrics_data, cellLoc='center', loc='center',
                         colWidths=[0.4, 0.3, 0.3])
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 2)

        # Style header row
        for i in range(3):
            table[(0, i)].set_facecolor('#2E86AB')
            table[(0, i)].set_text_props(weight='bold', color='white')

        # Alternate row colors
        for i in range(1, len(metrics_data)):
            for j in range(3):
                if i % 2 == 0:
                    table[(i, j)].set_facecolor('#F0F0F0')

        plt.title(f'{self.symbol} - Performance Metrics',
                  fontsize=14, fontweight='bold', pad=20)

        filepath = os.path.join(save_dir, f'{self.symbol}_performance_metrics.png')
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved metrics table to {filepath}")
        plt.close()

    def save_results(self, save_dir='backtest_results'):
        """Save all results to CSV"""
        os.makedirs(save_dir, exist_ok=True)

        # Save merged data with signals
        filepath = os.path.join(save_dir, f'{self.symbol}_backtest_data.csv')
        self.merged_df.to_csv(filepath, index=False)
        print(f"✓ Saved backtest data to {filepath}")

        # Save metrics
        metrics_df = pd.DataFrame([self.metrics])
        filepath = os.path.join(save_dir, f'{self.symbol}_metrics.csv')
        metrics_df.to_csv(filepath, index=False)
        print(f"✓ Saved metrics to {filepath}")

    def run_complete_backtest(self, buy_threshold=0.15, sell_threshold=-0.15):
        """Run the complete backtesting pipeline"""
        try:
            # Execute all steps
            self.collect_all_data()
            self.analyze_sentiment()
            self.merge_data()
            metrics = self.run_strategy(buy_threshold, sell_threshold)

            # Print results
            self.strategy.print_performance_summary(metrics)

            # Create visualizations
            self.create_visualizations()

            # Save results
            self.save_results()

            print("\n" + "=" * 60)
            print("✅ BACKTEST COMPLETE!")
            print("=" * 60)
            print(f"\nCheck the 'backtest_results' folder for:")
            print("  📊 Performance charts")
            print("  📈 Metrics table")
            print("  📁 Raw data CSV files")

            return metrics

        except Exception as e:
            print(f"\n❌ Backtest failed: {str(e)}")
            import traceback
            traceback.print_exc()
            return None


# Main execution
if __name__ == "__main__":
    print("🚀 Sentiment Trading Backtest Engine")
    print("=" * 60)

    # Run backtest for Apple stock
    backtest = BacktestEngine(
        stock_symbol='AAPL',
        period='6mo'  # Test on 6 months of data
    )

    # Run complete backtest
    metrics = backtest.run_complete_backtest(
        buy_threshold=0.15,
        sell_threshold=-0.15
    )