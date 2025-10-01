"""
Flask Web Application for Sentiment Trading System
Main application file
"""

# FIX FOR MAC: Prevent GUI issues
import os
os.environ['MPLBACKEND'] = 'Agg'
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

import matplotlib
matplotlib.use('Agg')

from flask import Flask, render_template, request, jsonify
import pandas as pd
import numpy as np
import sys
import json
from datetime import datetime
import threading

# Add parent directory to path so we can import our modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backtesting.backtest_engine import BacktestEngine

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this-in-production'

# Store backtest results temporarily in memory
backtest_results = {}


def make_json_safe(obj):
    """Convert NumPy/Pandas types to Python native types for JSON serialization"""
    if obj is None or (isinstance(obj, float) and (pd.isna(obj) or np.isnan(obj) or np.isinf(obj))):
        return None
    elif isinstance(obj, dict):
        return {key: make_json_safe(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [make_json_safe(item) for item in obj]
    elif isinstance(obj, (np.integer, np.int64, np.int32, np.int16, np.int8)):
        return int(obj)
    elif isinstance(obj, (np.floating, np.float64, np.float32, np.float16)):
        return float(obj)
    elif isinstance(obj, np.bool_):
        return bool(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, (pd.Timestamp)):
        return str(obj)
    elif hasattr(obj, 'item'):  # NumPy scalar
        return obj.item()
    else:
        return obj


@app.route('/')
def home():
    """Home page - shows the main interface"""
    return render_template('index.html')


@app.route('/api/run-backtest', methods=['POST'])
def run_backtest():
    """API endpoint to start a backtest"""
    try:
        data = request.get_json()

        stock_symbol = data.get('stock', 'AAPL').upper()
        period = data.get('period', '6mo')
        buy_threshold = float(data.get('buyThreshold', 0.15))
        sell_threshold = float(data.get('sellThreshold', -0.15))

        # Create unique ID for this backtest
        backtest_id = f"{stock_symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"

        # Initialize as running
        backtest_results[backtest_id] = {
            'status': 'running',
            'message': 'Starting backtest...'
        }

        # Run backtest in background thread
        def run_backtest_async():
            try:
                print(f"\n{'=' * 60}")
                print(f"Starting backtest for {stock_symbol}")
                print(f"{'=' * 60}\n")

                backtest = BacktestEngine(
                    stock_symbol=stock_symbol,
                    period=period
                )

                # Collect data
                backtest.collect_all_data()
                backtest.analyze_sentiment()
                backtest.merge_data()

                # Run strategy
                metrics = backtest.run_strategy(buy_threshold, sell_threshold)

                # Create visualizations - FIXED PATH
                save_dir = f'static/results/{backtest_id}'
                backtest.create_visualizations(save_dir=save_dir)

                # Convert metrics manually to avoid JSON errors
                safe_metrics = {
                    'Annualized Strategy Return (%)': float(metrics['Annualized Strategy Return (%)']),
                    'Total Strategy Return (%)': float(metrics['Total Strategy Return (%)']),
                    'Total Market Return (%)': float(metrics['Total Market Return (%)']),
                    'Outperformance (%)': float(metrics['Outperformance (%)']),
                    'Sharpe Ratio (Strategy)': float(metrics['Sharpe Ratio (Strategy)']),
                    'Sharpe Ratio (Market)': float(metrics['Sharpe Ratio (Market)']),
                    'Maximum Drawdown (%)': float(metrics['Maximum Drawdown (%)']),
                    'Win Rate (%)': float(metrics['Win Rate (%)']),
                    'Number of Trades': int(metrics['Number of Trades']),
                    'Strategy Volatility (%)': float(metrics['Strategy Volatility (%)']),
                    'Market Volatility (%)': float(metrics['Market Volatility (%)'])
                }

                # Convert data safely - skip if too large
                try:
                    data_records = backtest.merged_df.tail(30).to_dict('records')
                    safe_data = [make_json_safe(record) for record in data_records]
                except:
                    safe_data = []  # Skip data if conversion fails

                # Store results
                backtest_results[backtest_id] = {
                    'status': 'completed',
                    'metrics': safe_metrics,
                    'stock': stock_symbol,
                    'data': safe_data
                }

                print(f"\n✅ Backtest {backtest_id} completed successfully!\n")

            except Exception as e:
                import traceback
                print(f"\n❌ Backtest {backtest_id} failed: {str(e)}")
                traceback.print_exc()
                backtest_results[backtest_id] = {
                    'status': 'failed',
                    'error': str(e)
                }

        # Start background thread
        thread = threading.Thread(target=run_backtest_async)
        thread.daemon = True
        thread.start()

        # Return backtest ID immediately
        return jsonify({
            'success': True,
            'backtest_id': backtest_id,
            'message': 'Backtest started. This may take 2-3 minutes...'
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400


@app.route('/api/backtest-status/<backtest_id>')
def backtest_status(backtest_id):
    """Check the status of a running backtest"""
    if backtest_id not in backtest_results:
        return jsonify({
            'status': 'running',
            'message': 'Processing...'
        })

    result = backtest_results[backtest_id]

    if result['status'] == 'completed':
        try:
            return jsonify({
                'status': 'completed',
                'metrics': result['metrics'],
                'data': result.get('data', []),
                'chart_url': f'/static/results/{backtest_id}/{result["stock"]}_backtest_charts.png',
                'metrics_url': f'/static/results/{backtest_id}/{result["stock"]}_performance_metrics.png'
            })
        except Exception as e:
            print(f"❌ Error returning results: {str(e)}")
            # Return minimal safe version
            return jsonify({
                'status': 'completed',
                'metrics': result['metrics'],
                'data': [],
                'chart_url': f'/static/results/{backtest_id}/{result["stock"]}_backtest_charts.png',
                'metrics_url': f'/static/results/{backtest_id}/{result["stock"]}_performance_metrics.png'
            })

    elif result['status'] == 'failed':
        return jsonify({
            'status': 'failed',
            'error': result['error']
        }), 400
    else:
        return jsonify({
            'status': 'running',
            'message': result.get('message', 'Still processing...')
        })


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('static/results', exist_ok=True)

    print("\n" + "=" * 60)
    print("🚀 Starting Sentiment Trading Web App")
    print("=" * 60)
    print("\n📱 Open your browser and go to: http://localhost:5000")
    print("\n⚠️  Press Ctrl+C to stop the server\n")

    app.run(debug=True, host='127.0.0.1', port=5000, use_reloader=False)