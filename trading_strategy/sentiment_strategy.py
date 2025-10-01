"""
Sentiment-Based Trading Strategy
Generates buy/sell signals based on sentiment analysis
"""

import pandas as pd
import numpy as np


class SentimentTradingStrategy:
    """
    Trading strategy based on sentiment scores

    Strategy Logic:
    - BUY when sentiment is strongly positive
    - SELL when sentiment is strongly negative
    - HOLD when sentiment is neutral
    """

    def __init__(self, buy_threshold=0.15, sell_threshold=-0.15):
        """
        Initialize strategy with thresholds

        Args:
            buy_threshold: Minimum compound score to trigger BUY (default 0.15)
            sell_threshold: Maximum compound score to trigger SELL (default -0.15)
        """
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold

        print(f"📊 Strategy initialized:")
        print(f"  BUY threshold: {buy_threshold}")
        print(f"  SELL threshold: {sell_threshold}")

    def generate_signals(self, df):
        """
        Generate trading signals from sentiment data

        Args:
            df: DataFrame with sentiment_compound column

        Returns:
            DataFrame with added 'signal' column
            1 = BUY, -1 = SELL, 0 = HOLD
        """
        if 'sentiment_compound' not in df.columns:
            print("✗ DataFrame needs 'sentiment_compound' column")
            return df

        print("\n📈 Generating trading signals...")

        # Initialize signal column
        df['signal'] = 0

        # Generate signals based on thresholds
        df.loc[df['sentiment_compound'] >= self.buy_threshold, 'signal'] = 1  # BUY
        df.loc[df['sentiment_compound'] <= self.sell_threshold, 'signal'] = -1  # SELL

        # Add signal labels for clarity
        df['signal_label'] = df['signal'].map({
            1: 'BUY',
            -1: 'SELL',
            0: 'HOLD'
        })

        # Count signals
        buy_signals = (df['signal'] == 1).sum()
        sell_signals = (df['signal'] == -1).sum()
        hold_signals = (df['signal'] == 0).sum()

        print(f"✓ Signals generated:")
        print(f"  📈 BUY: {buy_signals} ({buy_signals / len(df) * 100:.1f}%)")
        print(f"  📉 SELL: {sell_signals} ({sell_signals / len(df) * 100:.1f}%)")
        print(f"  ➡️  HOLD: {hold_signals} ({hold_signals / len(df) * 100:.1f}%)")

        return df

    def add_position_column(self, df):
        """
        Convert signals to positions (1 = long, 0 = no position, -1 = short)
        Position changes only when we get a new signal

        Args:
            df: DataFrame with signal column

        Returns:
            DataFrame with 'position' column
        """
        if 'signal' not in df.columns:
            print("✗ Need to generate signals first!")
            return df

        df['position'] = 0

        # Start with no position
        current_position = 0

        for i in range(len(df)):
            if df['signal'].iloc[i] == 1:  # BUY signal
                current_position = 1  # Enter long position
            elif df['signal'].iloc[i] == -1:  # SELL signal
                current_position = 0  # Exit position (or go short)
            # If signal is 0 (HOLD), maintain current position

            df.loc[df.index[i], 'position'] = current_position

        return df

    def calculate_strategy_returns(self, df):
        """
        Calculate returns from following the strategy

        Args:
            df: DataFrame with position and returns columns

        Returns:
            DataFrame with strategy_returns column
        """
        if 'position' not in df.columns or 'returns' not in df.columns:
            print("✗ Need position and returns columns")
            return df

        print("\n💰 Calculating strategy returns...")

        # Strategy returns = position * next day's returns
        # We use shift because we act on today's signal for tomorrow's returns
        df['strategy_returns'] = df['position'].shift(1) * df['returns']

        # Calculate cumulative returns
        df['cumulative_returns'] = (1 + df['returns']).cumprod() - 1
        df['cumulative_strategy_returns'] = (1 + df['strategy_returns'].fillna(0)).cumprod() - 1

        # Calculate buy and hold returns
        df['buy_hold_returns'] = df['cumulative_returns']

        print("✓ Returns calculated")

        return df

    def get_performance_metrics(self, df):
        """
        Calculate performance metrics

        Returns:
            Dictionary with performance statistics
        """
        if 'strategy_returns' not in df.columns:
            print("✗ Calculate strategy returns first")
            return {}

        # Remove NaN values
        strategy_returns = df['strategy_returns'].dropna()
        market_returns = df['returns'].dropna()

        # Calculate metrics
        total_strategy_return = df['cumulative_strategy_returns'].iloc[-1] * 100
        total_market_return = df['cumulative_returns'].iloc[-1] * 100

        # Annualized returns (assuming 252 trading days per year)
        n_days = len(strategy_returns)
        years = n_days / 252

        annualized_strategy = ((1 + df['cumulative_strategy_returns'].iloc[-1]) ** (1 / years) - 1) * 100
        annualized_market = ((1 + df['cumulative_returns'].iloc[-1]) ** (1 / years) - 1) * 100

        # Volatility (annualized)
        strategy_vol = strategy_returns.std() * np.sqrt(252) * 100
        market_vol = market_returns.std() * np.sqrt(252) * 100

        # Sharpe Ratio (assuming risk-free rate = 0)
        sharpe_strategy = (strategy_returns.mean() / strategy_returns.std()) * np.sqrt(
            252) if strategy_returns.std() != 0 else 0
        sharpe_market = (market_returns.mean() / market_returns.std()) * np.sqrt(
            252) if market_returns.std() != 0 else 0

        # Maximum Drawdown
        cumulative = (1 + strategy_returns).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min() * 100

        # Win rate
        winning_days = (strategy_returns > 0).sum()
        total_trading_days = (strategy_returns != 0).sum()
        win_rate = (winning_days / total_trading_days * 100) if total_trading_days > 0 else 0

        metrics = {
            'Total Strategy Return (%)': total_strategy_return,
            'Total Market Return (%)': total_market_return,
            'Outperformance (%)': total_strategy_return - total_market_return,
            'Annualized Strategy Return (%)': annualized_strategy,
            'Annualized Market Return (%)': annualized_market,
            'Strategy Volatility (%)': strategy_vol,
            'Market Volatility (%)': market_vol,
            'Sharpe Ratio (Strategy)': sharpe_strategy,
            'Sharpe Ratio (Market)': sharpe_market,
            'Maximum Drawdown (%)': max_drawdown,
            'Win Rate (%)': win_rate,
            'Number of Trades': total_trading_days
        }

        return metrics

    def print_performance_summary(self, metrics):
        """Print a nice summary of performance metrics"""
        print("\n" + "=" * 60)
        print("📊 STRATEGY PERFORMANCE SUMMARY")
        print("=" * 60)

        print("\n💰 Returns:")
        print(f"  Strategy Total Return: {metrics['Total Strategy Return (%)']:.2f}%")
        print(f"  Market Total Return: {metrics['Total Market Return (%)']:.2f}%")
        print(f"  Outperformance: {metrics['Outperformance (%)']:.2f}%")

        print("\n📈 Annualized Metrics:")
        print(f"  Strategy Return: {metrics['Annualized Strategy Return (%)']:.2f}%")
        print(f"  Market Return: {metrics['Annualized Market Return (%)']:.2f}%")

        print("\n📊 Risk Metrics:")
        print(f"  Strategy Volatility: {metrics['Strategy Volatility (%)']:.2f}%")
        print(f"  Sharpe Ratio: {metrics['Sharpe Ratio (Strategy)']:.2f}")
        print(f"  Max Drawdown: {metrics['Maximum Drawdown (%)']:.2f}%")

        print("\n🎯 Trading Stats:")
        print(f"  Win Rate: {metrics['Win Rate (%)']:.2f}%")
        print(f"  Number of Trades: {metrics['Number of Trades']}")

        # Overall verdict
        if metrics['Outperformance (%)'] > 0:
            print("\n✅ Strategy BEAT the market! 🎉")
        else:
            print("\n⚠️ Strategy underperformed the market")

    def optimize_thresholds(self, df, buy_range=None, sell_range=None):
        """
        Find optimal buy/sell thresholds by testing different values

        Args:
            df: DataFrame with sentiment and price data
            buy_range: List of buy thresholds to test
            sell_range: List of sell thresholds to test

        Returns:
            Dictionary with best thresholds and performance
        """
        if buy_range is None:
            buy_range = np.arange(0.05, 0.30, 0.05)  # Test 0.05 to 0.25

        if sell_range is None:
            sell_range = np.arange(-0.30, -0.05, 0.05)  # Test -0.25 to -0.05

        print("\n🔧 Optimizing strategy thresholds...")
        print(
            f"Testing {len(buy_range)} buy × {len(sell_range)} sell thresholds = {len(buy_range) * len(sell_range)} combinations")

        best_return = -float('inf')
        best_params = {}

        results = []

        for buy_thresh in buy_range:
            for sell_thresh in sell_range:
                # Create strategy with these thresholds
                temp_strategy = SentimentTradingStrategy(buy_thresh, sell_thresh)

                # Make a copy of the dataframe
                temp_df = df.copy()

                # Generate signals and calculate returns
                temp_df = temp_strategy.generate_signals(temp_df)
                temp_df = temp_strategy.add_position_column(temp_df)
                temp_df = temp_strategy.calculate_strategy_returns(temp_df)

                # Get performance
                metrics = temp_strategy.get_performance_metrics(temp_df)

                if metrics:
                    annualized_return = metrics['Annualized Strategy Return (%)']

                    results.append({
                        'buy_threshold': buy_thresh,
                        'sell_threshold': sell_thresh,
                        'annualized_return': annualized_return,
                        'sharpe_ratio': metrics['Sharpe Ratio (Strategy)'],
                        'max_drawdown': metrics['Maximum Drawdown (%)']
                    })

                    if annualized_return > best_return:
                        best_return = annualized_return
                        best_params = {
                            'buy_threshold': buy_thresh,
                            'sell_threshold': sell_thresh,
                            'performance': metrics
                        }

        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('annualized_return', ascending=False)

        print("\n✓ Optimization complete!")
        print("\n🏆 Top 5 Parameter Combinations:")
        print(results_df.head().to_string(index=False))

        print(f"\n🎯 Best Parameters:")
        print(f"  Buy Threshold: {best_params['buy_threshold']:.2f}")
        print(f"  Sell Threshold: {best_params['sell_threshold']:.2f}")
        print(f"  Expected Annualized Return: {best_return:.2f}%")

        return best_params, results_df


# Example usage
if __name__ == "__main__":
    # This is just for testing - we'll use it in backtesting
    print("🎯 Sentiment Trading Strategy Module")
    print("This will be used in the backtesting system")

    # Create sample data for demonstration
    dates = pd.date_range('2024-01-01', periods=100)
    sample_data = pd.DataFrame({
        'date': dates,
        'close': np.random.randn(100).cumsum() + 100,
        'returns': np.random.randn(100) * 0.02,
        'sentiment_compound': np.random.randn(100) * 0.3
    })

    # Initialize strategy
    strategy = SentimentTradingStrategy(buy_threshold=0.15, sell_threshold=-0.15)

    # Generate signals
    sample_data = strategy.generate_signals(sample_data)
    sample_data = strategy.add_position_column(sample_data)
    sample_data = strategy.calculate_strategy_returns(sample_data)

    # Get metrics
    metrics = strategy.get_performance_metrics(sample_data)
    strategy.print_performance_summary(metrics)

    print("\n✓ Strategy module ready for backtesting!")