"""
Emotion Detection Engine using NRCLex (NRC Emotion Lexicon).
Detects: Joy, Anger, Sadness, Fear, Surprise, Disgust, Trust, Anticipation
"""
from nrclex import NRCLex
from config import Config


class EmotionEngine:
    EMOTIONS = Config.EMOTIONS

    def analyze(self, text: str) -> dict:
        """Detect emotions and return scores + dominant emotion."""
        if not text or not text.strip():
            return self._empty_result()

        try:
            emotion = NRCLex()
            emotion.load_raw_text(text)
            raw_freq = emotion.raw_emotion_scores
            affect = emotion.affect_frequencies

            # Build normalized scores for the 8 core emotions
            scores = {}
            for e in self.EMOTIONS:
                scores[e] = round(affect.get(e, 0.0), 4)

            total = sum(scores.values())
            if total > 0:
                percentages = {k: round(v / total * 100, 1) for k, v in scores.items()}
            else:
                percentages = {k: 0.0 for k in scores}

            # Dominant emotion
            dominant = max(scores, key=scores.get) if any(scores.values()) else 'neutral'
            dominant_score = scores.get(dominant, 0)

            return {
                'emotions': scores,
                'percentages': percentages,
                'dominant_emotion': dominant,
                'dominant_score': round(dominant_score * 100, 1),
                'raw_words': dict(list(raw_freq.items())[:10]),  # top 10 emotion words
                'has_emotions': total > 0
            }
        except Exception as e:
            return self._empty_result(str(e))

    def _empty_result(self, error: str = None) -> dict:
        return {
            'emotions': {e: 0.0 for e in self.EMOTIONS},
            'percentages': {e: 0.0 for e in self.EMOTIONS},
            'dominant_emotion': 'neutral',
            'dominant_score': 0.0,
            'raw_words': {},
            'has_emotions': False,
            'error': error
        }
