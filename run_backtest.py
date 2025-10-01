"""
Main script to run backtests
Easy-to-use interface for testing your strategy
"""

from backtesting.backtest_engine import BacktestEngine


def run_single_stock_backtest():
    """Run backtest for a single stock"""
    print("\n🎯 SINGLE STOCK BACKTEST")
    print("=" * 60)

    # Choose your stock
    stock = input("\nEnter stock symbol (e.g., AAPL, TSLA, GOOGL): ").upper()

    # Choose time period
    print("\nTime periods:")
    print("  1. 1 month (1mo)")
    print("  2. 3 months (3mo)")
    print("  3. 6 months (6mo) - Recommended")
    print("  4. 1 year (1y)")

    period_choice = input("\nChoose period (1-4) [default: 3]: ") or "3"
    period_map = {'1': '1mo', '2': '3mo', '3': '6mo', '4': '1y'}
    period = period_map.get(period_choice, '6mo')

    # Choose thresholds
    print("\nStrategy thresholds (press Enter for defaults):")
    buy_threshold = input("  Buy threshold [0.15]: ") or "0.15"
    sell_threshold = input("  Sell threshold [-0.15]: ") or "-0.15"

    buy_threshold = float(buy_threshold)
    sell_threshold = float(sell_threshold)

    # Run backtest
    print(f"\n🚀 Starting backtest for {stock}...")

    backtest = BacktestEngine(stock_symbol=stock, period=period)
    metrics = backtest.run_complete_backtest(buy_threshold, sell_threshold)

    if metrics:
        print("\n✅ Backtest completed successfully!")
        print(f"\n💡 Key Result: {metrics['Annualized Strategy Return (%)']:.2f}% annualized return")

        # Ask if they want to try different thresholds
        optimize = input("\n🔧 Want to optimize thresholds? (y/n): ").lower()

        if optimize == 'y':
            print("\n⏳ Running optimization (this may take a few minutes)...")
            best_params, results = backtest.strategy.optimize_thresholds(backtest.merged_df)

            if best_params:
                print(f"\n🎯 Recommended settings for {stock}:")
                print(f"  Buy threshold: {best_params['buy_threshold']:.2f}")
                print(f"  Sell threshold: {best_params['sell_threshold']:.2f}")
                print(f"  Expected return: {best_params['performance']['Annualized Strategy Return (%)']:.2f}%")


def run_multiple_stocks_backtest():
    """Run backtest for multiple stocks"""
    print("\n🎯 MULTIPLE STOCKS BACKTEST")
    print("=" * 60)

    # Get stock list
    stocks_input = input("\nEnter stock symbols separated by commas (e.g., AAPL,TSLA,GOOGL): ")
    stocks = [s.strip().upper() for s in stocks_input.split(',')]

    period = input("Time period (1mo/3mo/6mo/1y) [6mo]: ") or "6mo"

    buy_threshold = float(input("Buy threshold [0.15]: ") or "0.15")
    sell_threshold = float(input("Sell threshold [-0.15]: ") or "-0.15")

    # Run backtest for each stock
    results = []

    for stock in stocks:
        print(f"\n{'=' * 60}")
        print(f"Testing {stock}...")
        print(f"{'=' * 60}")

        try:
            backtest = BacktestEngine(stock_symbol=stock, period=period)
            metrics = backtest.run_complete_backtest(buy_threshold, sell_threshold)

            if metrics:
                results.append({
                    'Stock': stock,
                    'Annualized Return (%)': metrics['Annualized Strategy Return (%)'],
                    'Sharpe Ratio': metrics['Sharpe Ratio (Strategy)'],
                    'Max Drawdown (%)': metrics['Maximum Drawdown (%)'],
                    'Win Rate (%)': metrics['Win Rate (%)']
                })
        except Exception as e:
            print(f"❌ Failed to backtest {stock}: {str(e)}")
            continue

    # Print comparison
    if results:
        import pandas as pd

        print("\n" + "=" * 60)
        print("📊 COMPARISON SUMMARY")
        print("=" * 60)

        results_df = pd.DataFrame(results)
        results_df = results_df.sort_values('Annualized Return (%)', ascending=False)

        print("\n" + results_df.to_string(index=False))

        best_stock = results_df.iloc[0]['Stock']
        best_return = results_df.iloc[0]['Annualized Return (%)']

        print(f"\n🏆 Best Performer: {best_stock} with {best_return:.2f}% annualized return")


def main():
    """Main menu"""
    print("\n" + "=" * 60)
    print("🎯 SENTIMENT TRADING BACKTEST SYSTEM")
    print("=" * 60)
    print("\nThis will:")
    print("  1. Collect news and Reddit data")
    print("  2. Analyze sentiment using AI")
    print("  3. Generate trading signals")
    print("  4. Calculate performance metrics")
    print("  5. Create visualizations")

    print("\n📌 Options:")
    print("  1. Single stock backtest")
    print("  2. Multiple stocks comparison")
    print("  3. Exit")

    choice = input("\nChoose option (1-3): ")

    if choice == '1':
        run_single_stock_backtest()
    elif choice == '2':
        run_multiple_stocks_backtest()
    else:
        print("\n👋 Goodbye!")
        return

    # Ask if they want to run another
    another = input("\n🔄 Run another backtest? (y/n): ").lower()
    if another == 'y':
        main()


if __name__ == "__main__":
    main()