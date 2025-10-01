"""
Sentiment Analysis using FinBERT
This uses AI to determine if news/tweets/posts are positive or negative
"""

import pandas as pd
import numpy as np
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
from tqdm import tqdm
import os
os.environ['KMP_DUPLICATE_LIB_OK'] = 'TRUE'  # Fix for Mac threading issues

class SentimentAnalyzer:
    """
    Analyzes sentiment of financial text using FinBERT model
    FinBERT is specifically trained on financial news and reports
    """

    def __init__(self):
        """Initialize the FinBERT model"""
        print("🤖 Loading FinBERT model (this may take a minute first time)...")

        # Load FinBERT model and tokenizer
        model_name = "ProsusAI/finbert"

        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_name)

        # Move to GPU if available (faster processing)
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model.to(self.device)

        print(f"✓ Model loaded on {self.device}")
        print(f"✓ Model can classify: positive, negative, neutral\n")

    def analyze_text(self, text):
        """
        Analyze sentiment of a single text

        Args:
            text: String to analyze

        Returns:
            Dictionary with sentiment label and confidence scores
        """
        if not text or len(text.strip()) == 0:
            return {
                'label': 'neutral',
                'positive': 0.0,
                'negative': 0.0,
                'neutral': 1.0,
                'compound': 0.0
            }

        # Truncate very long text (BERT has 512 token limit)
        text = text[:512]

        # Tokenize text
        inputs = self.tokenizer(text, return_tensors="pt",
                               padding=True, truncation=True,
                               max_length=512)

        # Move to same device as model
        inputs = {k: v.to(self.device) for k, v in inputs.items()}

        # Get predictions
        with torch.no_grad():
            outputs = self.model(**inputs)

        # Convert to probabilities
        probs = torch.nn.functional.softmax(outputs.logits, dim=-1)
        probs = probs.cpu().numpy()[0]

        # FinBERT outputs: [positive, negative, neutral]
        labels = ['positive', 'negative', 'neutral']
        sentiment_dict = dict(zip(labels, probs))

        # Determine primary sentiment
        predicted_label = labels[np.argmax(probs)]

        # Calculate compound score (-1 to 1)
        # Positive contributes positively, negative contributes negatively
        compound = sentiment_dict['positive'] - sentiment_dict['negative']

        return {
            'label': predicted_label,
            'positive': float(sentiment_dict['positive']),
            'negative': float(sentiment_dict['negative']),
            'neutral': float(sentiment_dict['neutral']),
            'compound': float(compound)
        }

    def analyze_dataframe(self, df, text_column='text'):
        """
        Analyze sentiment for all texts in a DataFrame

        Args:
            df: DataFrame with text data
            text_column: Name of column containing text

        Returns:
            DataFrame with added sentiment columns
        """
        if df.empty:
            print("⚠ DataFrame is empty, skipping sentiment analysis")
            return df

        if text_column not in df.columns:
            print(f"⚠ Column '{text_column}' not found. Available: {df.columns.tolist()}")
            return df

        print(f"🔍 Analyzing sentiment for {len(df)} texts...")

        # Prepare lists to store results
        labels = []
        positive_scores = []
        negative_scores = []
        neutral_scores = []
        compound_scores = []

        # Analyze each text with progress bar
        for text in tqdm(df[text_column], desc="Processing"):
            # Combine title and description/content if available
            if 'title' in df.columns and text_column != 'title':
                combined_text = str(df.loc[df[text_column] == text, 'title'].values[0]) + " " + str(text)
            else:
                combined_text = str(text)

            result = self.analyze_text(combined_text)

            labels.append(result['label'])
            positive_scores.append(result['positive'])
            negative_scores.append(result['negative'])
            neutral_scores.append(result['neutral'])
            compound_scores.append(result['compound'])

        # Add results to DataFrame
        df['sentiment'] = labels
        df['positive_score'] = positive_scores
        df['negative_score'] = negative_scores
        df['neutral_score'] = neutral_scores
        df['compound_score'] = compound_scores

        print("✓ Sentiment analysis complete!")

        # Print summary statistics
        sentiment_counts = df['sentiment'].value_counts()
        print("\n📊 Sentiment Distribution:")
        for sentiment, count in sentiment_counts.items():
            percentage = (count / len(df)) * 100
            print(f"  {sentiment.capitalize()}: {count} ({percentage:.1f}%)")

        avg_compound = df['compound_score'].mean()
        print(f"\n📈 Average Compound Score: {avg_compound:.3f}")
        print("   (-1 = very negative, 0 = neutral, +1 = very positive)")

        return df

    def get_daily_sentiment(self, df, date_column='date'):
        """
        Calculate average sentiment per day
        Useful for time-series analysis

        Args:
            df: DataFrame with sentiment scores
            date_column: Name of date column

        Returns:
            DataFrame with daily aggregated sentiment
        """
        if df.empty or 'compound_score' not in df.columns:
            return pd.DataFrame()

        # Convert date to datetime if not already
        df[date_column] = pd.to_datetime(df[date_column])

        # Group by date and calculate average sentiment
        daily = df.groupby(df[date_column].dt.date).agg({
            'compound_score': 'mean',
            'positive_score': 'mean',
            'negative_score': 'mean',
            'sentiment': lambda x: x.value_counts().index[0]  # Most common sentiment
        }).reset_index()

        daily.columns = ['date', 'avg_compound', 'avg_positive',
                        'avg_negative', 'dominant_sentiment']

        return daily


# Example usage and testing
if __name__ == "__main__":
    # Test the sentiment analyzer
    analyzer = SentimentAnalyzer()

    # Test with sample financial texts
    test_texts = [
        "Apple reports record-breaking quarterly earnings, stock surges",
        "Company faces major lawsuit, shares plummet",
        "Microsoft announces new product line",
        "Tesla deliveries exceed expectations, investors optimistic",
        "Economic uncertainty weighs on market sentiment"
    ]

    print("Testing sentiment analysis:\n")
    for text in test_texts:
        result = analyzer.analyze_text(text)
        print(f"Text: {text}")
        print(f"  → Sentiment: {result['label'].upper()}")
        print(f"  → Compound Score: {result['compound']:.3f}")
        print(f"  → Confidence: P={result['positive']:.2f}, "
              f"Neg={result['negative']:.2f}, Neu={result['neutral']:.2f}\n")

    # Test with DataFrame
    print("\n" + "="*60)
    print("Testing with DataFrame:")

    test_df = pd.DataFrame({
        'date': pd.date_range('2024-01-01', periods=5),
        'text': test_texts,
        'stock': ['AAPL', 'AAPL', 'MSFT', 'TSLA', 'SPY']
    })

    result_df = analyzer.analyze_dataframe(test_df, text_column='text')

    print("\n📊 Results:")
    print(result_df[['text', 'sentiment', 'compound_score']])