"""
SQLite database models using Flask-SQLAlchemy.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Analysis(db.Model):
    """Single text analysis record."""
    __tablename__ = 'analyses'

    id = db.Column(db.Integer, primary_key=True)
    text = db.Column(db.Text, nullable=False)
    sentiment = db.Column(db.String(20), nullable=False)
    score = db.Column(db.Float, nullable=False)
    confidence = db.Column(db.Float)
    polarity = db.Column(db.Float)
    subjectivity = db.Column(db.Float)
    dominant_emotion = db.Column(db.String(50))
    source = db.Column(db.String(100), default='Text Input')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Emotion scores stored as floats
    joy = db.Column(db.Float, default=0.0)
    anger = db.Column(db.Float, default=0.0)
    sadness = db.Column(db.Float, default=0.0)
    fear = db.Column(db.Float, default=0.0)
    surprise = db.Column(db.Float, default=0.0)
    disgust = db.Column(db.Float, default=0.0)
    trust = db.Column(db.Float, default=0.0)
    anticipation = db.Column(db.Float, default=0.0)

    def to_dict(self):
        return {
            'id': self.id,
            'text': self.text,
            'sentiment': self.sentiment,
            'score': self.score,
            'confidence': self.confidence,
            'polarity': self.polarity,
            'subjectivity': self.subjectivity,
            'dominant_emotion': self.dominant_emotion,
            'source': self.source,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'emotions': {
                'joy': self.joy, 'anger': self.anger, 'sadness': self.sadness,
                'fear': self.fear, 'surprise': self.surprise, 'disgust': self.disgust,
                'trust': self.trust, 'anticipation': self.anticipation
            }
        }


class BatchJob(db.Model):
    """Batch dataset analysis job record."""
    __tablename__ = 'batch_jobs'

    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255))
    source_label = db.Column(db.String(100))
    total_records = db.Column(db.Integer)
    positive_count = db.Column(db.Integer, default=0)
    negative_count = db.Column(db.Integer, default=0)
    neutral_count = db.Column(db.Integer, default=0)
    average_score = db.Column(db.Float)
    results_json = db.Column(db.Text)  # JSON blob of full results
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'source_label': self.source_label,
            'total_records': self.total_records,
            'positive_count': self.positive_count,
            'negative_count': self.negative_count,
            'neutral_count': self.neutral_count,
            'average_score': self.average_score,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S'),
        }
