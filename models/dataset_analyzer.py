"""
Batch Dataset Analyzer — processes uploaded CSV files row by row.
"""
import pandas as pd
import numpy as np
from models.sentiment_engine import SentimentEngine
from models.emotion_engine import EmotionEngine


class DatasetAnalyzer:
    TEXT_COLUMN_HINTS = ['text', 'review', 'comment', 'post', 'headline',
                         'content', 'message', 'tweet', 'body', 'description']

    def __init__(self):
        self.sentiment_engine = SentimentEngine()
        self.emotion_engine = EmotionEngine()

    def detect_text_column(self, df: pd.DataFrame) -> str:
        """Auto-detect which column contains the primary text."""
        cols_lower = {c.lower(): c for c in df.columns}
        for hint in self.TEXT_COLUMN_HINTS:
            if hint in cols_lower:
                return cols_lower[hint]
        # Fallback: pick the column with the longest average string
        str_cols = df.select_dtypes(include='object').columns
        if len(str_cols) == 0:
            raise ValueError("No text columns found in CSV.")
        avg_len = {c: df[c].dropna().astype(str).str.len().mean() for c in str_cols}
        return max(avg_len, key=avg_len.get)

    def analyze(self, filepath: str, source_label: str = 'Uploaded Dataset') -> dict:
        """Full batch analysis of a CSV file."""
        df = pd.read_csv(filepath, encoding='utf-8', errors='replace')
        if df.empty:
            raise ValueError("CSV file is empty.")

        text_col = self.detect_text_column(df)
        texts = df[text_col].fillna('').astype(str).tolist()

        results = []
        sentiment_counts = {'Positive': 0, 'Negative': 0, 'Neutral': 0}
        emotion_totals = {e: 0.0 for e in ['joy', 'anger', 'sadness', 'fear',
                                             'surprise', 'disgust', 'trust', 'anticipation']}
        scores = []

        for i, text in enumerate(texts):
            if not text.strip():
                continue
            sent = self.sentiment_engine.analyze(text)
            emo = self.emotion_engine.analyze(text)

            sentiment_counts[sent['sentiment']] = sentiment_counts.get(sent['sentiment'], 0) + 1
            scores.append(sent['score'])

            for e, v in emo['emotions'].items():
                emotion_totals[e] += v

            results.append({
                'row': i + 1,
                'text': text[:200],
                'sentiment': sent['sentiment'],
                'score': sent['score'],
                'confidence': sent['confidence'],
                'polarity': sent['polarity'],
                'dominant_emotion': emo['dominant_emotion'],
                **{f'emotion_{k}': round(v * 100, 1) for k, v in emo['emotions'].items()}
            })

        total = len(results)
        avg_score = round(float(np.mean(scores)), 4) if scores else 0

        # Normalize emotion totals
        n = max(total, 1)
        emotion_avg = {k: round(v / n * 100, 2) for k, v in emotion_totals.items()}

        return {
            'source': source_label,
            'total_records': total,
            'text_column': text_col,
            'sentiment_distribution': sentiment_counts,
            'average_score': avg_score,
            'emotion_averages': emotion_avg,
            'results': results,
            'sentiment_percentages': {
                k: round(v / max(total, 1) * 100, 1)
                for k, v in sentiment_counts.items()
            }
        }
