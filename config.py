import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'sentiment-nlp-secret-key-2024')
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'sentiment.db')}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max upload
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    EXPORT_FOLDER = os.path.join(BASE_DIR, 'exports')
    SAMPLE_DATA_FOLDER = os.path.join(BASE_DIR, 'sample_data')

    # Sentiment thresholds (VADER compound score)
    POSITIVE_THRESHOLD = 0.05
    NEGATIVE_THRESHOLD = -0.05

    # Ensemble weights
    VADER_WEIGHT = 0.6
    TEXTBLOB_WEIGHT = 0.4

    # NRCLex emotions list
    EMOTIONS = ['joy', 'anger', 'sadness', 'fear', 'surprise', 'disgust', 'trust', 'anticipation']
    EMOTION_COLORS = {
        'joy': '#FFD700',
        'anger': '#FF4444',
        'sadness': '#4488FF',
        'fear': '#9B59B6',
        'surprise': '#FF9F43',
        'disgust': '#2ECC71',
        'trust': '#00CEC9',
        'anticipation': '#FD79A8'
    }
