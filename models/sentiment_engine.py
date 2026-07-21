"""
Sentiment Analysis Engine
Combines VADER and TextBlob for robust sentiment classification.
"""
import re
import string
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from textblob import TextBlob
from config import Config


class SentimentEngine:
    def __init__(self):
        self.vader = SentimentIntensityAnalyzer()

    def preprocess(self, text: str) -> str:
        """Light preprocessing: strip HTML, normalize whitespace."""
        text = re.sub(r'<[^>]+>', '', text)
        text = re.sub(r'http\S+|www\S+', '', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def analyze_vader(self, text: str) -> dict:
        scores = self.vader.polarity_scores(text)
        compound = scores['compound']
        if compound >= Config.POSITIVE_THRESHOLD:
            sentiment = 'Positive'
        elif compound <= Config.NEGATIVE_THRESHOLD:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'
        return {
            'sentiment': sentiment,
            'compound': compound,
            'positive': scores['pos'],
            'negative': scores['neg'],
            'neutral': scores['neu'],
        }

    def analyze_textblob(self, text: str) -> dict:
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity
        subjectivity = blob.sentiment.subjectivity
        if polarity > 0.05:
            sentiment = 'Positive'
        elif polarity < -0.05:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'
        return {
            'sentiment': sentiment,
            'polarity': round(polarity, 4),
            'subjectivity': round(subjectivity, 4),
        }

    def ensemble(self, vader_result: dict, tb_result: dict) -> dict:
        """Weighted ensemble of VADER compound and TextBlob polarity."""
        wv = Config.VADER_WEIGHT
        wt = Config.TEXTBLOB_WEIGHT
        ensemble_score = round(
            wv * vader_result['compound'] + wt * tb_result['polarity'], 4
        )
        # Confidence: distance from 0 scaled to 0-1
        confidence = round(min(abs(ensemble_score) * 2, 1.0) * 100, 1)

        if ensemble_score >= Config.POSITIVE_THRESHOLD:
            sentiment = 'Positive'
        elif ensemble_score <= Config.NEGATIVE_THRESHOLD:
            sentiment = 'Negative'
        else:
            sentiment = 'Neutral'

        return {
            'sentiment': sentiment,
            'score': ensemble_score,
            'confidence': confidence,
        }

    def analyze(self, text: str) -> dict:
        """Full analysis pipeline returning a comprehensive result dict."""
        clean = self.preprocess(text)
        vader_r = self.analyze_vader(clean)
        tb_r = self.analyze_textblob(clean)
        ens = self.ensemble(vader_r, tb_r)

        return {
            'text': text[:500],
            'sentiment': ens['sentiment'],
            'score': ens['score'],
            'confidence': ens['confidence'],
            'polarity': tb_r['polarity'],
            'subjectivity': tb_r['subjectivity'],
            'vader': {
                'compound': vader_r['compound'],
                'positive': vader_r['positive'],
                'negative': vader_r['negative'],
                'neutral': vader_r['neutral'],
            },
            'textblob': {
                'polarity': tb_r['polarity'],
                'subjectivity': tb_r['subjectivity'],
            }
        }
