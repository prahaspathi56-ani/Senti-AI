# 🧠 Senti-AI — Sentiment & Emotion Analysis Web App

> A full-stack NLP-powered web application that analyzes sentiment and detects emotions from text inputs and CSV datasets. Built with Flask, VADER, TextBlob, and NRCLex.

---

## 📸 Features

- **Single Text Analysis** — Instantly analyze any text for sentiment and emotion
- **Batch CSV Analysis** — Upload CSV files to analyze thousands of records at once
- **Ensemble Sentiment Model** — Combines VADER (60%) + TextBlob (40%) for higher accuracy
- **Emotion Detection** — Detects 8 core emotions: Joy, Anger, Sadness, Fear, Surprise, Disgust, Trust, Anticipation
- **Analysis History** — View, filter, and paginate past analyses
- **Trend Reports** — Visualize sentiment trends over time with interactive charts
- **Source Comparison** — Compare sentiment across different data sources
- **Export** — Download results as CSV or PDF reports
- **Sample Datasets** — Includes pre-loaded Amazon reviews, news headlines, and social media posts

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| **Backend** | Python 3.x, Flask 3.0, Flask-SQLAlchemy, Flask-CORS |
| **NLP / Sentiment** | VADER Sentiment, TextBlob |
| **Emotion Detection** | NRCLex (NRC Emotion Lexicon) |
| **Database** | SQLite (via SQLAlchemy ORM) |
| **Data Processing** | Pandas, NumPy |
| **Visualization** | Plotly, Matplotlib, Seaborn |
| **Export** | ReportLab (PDF), CSV |
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |

---

## 📁 Project Structure

```
Senti-AI/
│
├── app.py                  # Flask application entry point
├── config.py               # App configuration & NLP thresholds
├── setup.py                # First-time setup script
├── requirements.txt        # Python dependencies
│
├── models/
│   ├── sentiment_engine.py # VADER + TextBlob ensemble model
│   ├── emotion_engine.py   # NRCLex emotion detection
│   └── dataset_analyzer.py # Batch CSV analysis engine
│
├── routes/
│   ├── api.py              # REST API endpoints (/api/...)
│   └── pages.py            # Page rendering routes
│
├── utils/
│   ├── database.py         # SQLAlchemy models (Analysis, BatchJob)
│   └── export_utils.py     # CSV & PDF export helpers
│
├── templates/
│   ├── base.html           # Base layout template
│   ├── index.html          # Home / Single analysis page
│   ├── dataset.html        # Batch dataset upload page
│   ├── history.html        # Analysis history page
│   └── reports.html        # Trend reports & charts page
│
├── static/
│   ├── css/style.css       # App stylesheet
│   └── js/main.js          # Frontend JavaScript
│
└── sample_data/
    ├── amazon_reviews.csv
    ├── news_headlines.csv
    └── social_media.csv
```

---

## ⚙️ Getting Started

### 1. Clone the Repository

```bash
git clone https://github.com/prahaspathi56-ani/Senti-AI.git
cd Senti-AI
```

### 2. Create a Virtual Environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run First-Time Setup

This downloads required NLTK data packages:

```bash
python setup.py
```

### 5. Start the Application

```bash
python app.py
```

Open your browser at: **[http://127.0.0.1:5000](http://127.0.0.1:5000)**

---

## 🔌 REST API Reference

All endpoints are prefixed with `/api`.

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/api/analyze` | Analyze a single text input |
| `POST` | `/api/batch` | Upload & analyze a CSV dataset |
| `GET` | `/api/history` | Retrieve paginated analysis history |
| `GET` | `/api/stats` | Get overall statistics & emotion averages |
| `GET` | `/api/trends` | Sentiment trend data over time |
| `GET` | `/api/compare` | Compare sentiment across sources |
| `GET` | `/api/export/csv` | Export history as CSV |
| `GET` | `/api/export/pdf` | Export report as PDF |
| `GET` | `/api/batch/history` | List all batch jobs |
| `GET` | `/api/batch/<job_id>` | Get specific batch job results |

### Example: Analyze Text

```bash
curl -X POST http://127.0.0.1:5000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"text": "I absolutely love this product!", "source": "Review"}'
```

**Response:**
```json
{
  "id": 1,
  "sentiment": {
    "sentiment": "Positive",
    "score": 0.7906,
    "confidence": 100.0,
    "polarity": 0.625,
    "subjectivity": 0.6
  },
  "emotions": {
    "dominant_emotion": "joy",
    "dominant_score": 100.0,
    "emotions": { "joy": 1.0, "anger": 0.0, "sadness": 0.0, ... }
  },
  "saved": true
}
```

---

## 🧮 How the Sentiment Model Works

The app uses a **weighted ensemble** of two NLP models:

```
Ensemble Score = (VADER × 0.6) + (TextBlob × 0.4)
```

| Score Range | Sentiment |
|---|---|
| ≥ 0.05 | ✅ Positive |
| ≤ -0.05 | ❌ Negative |
| Between | ➖ Neutral |

**Confidence** is calculated as the distance from 0, scaled to 0–100%.

---

## 📊 Emotion Detection

Emotions are detected using the **NRC Emotion Lexicon** via `NRCLex`. Eight core emotions are tracked:

| Emotion | Color |
|---|---|
| 😊 Joy | Gold |
| 😠 Anger | Red |
| 😢 Sadness | Blue |
| 😨 Fear | Purple |
| 😲 Surprise | Orange |
| 🤢 Disgust | Green |
| 🤝 Trust | Teal |
| 🔮 Anticipation | Pink |

---

## 📦 CSV Upload Format

For batch analysis, upload a CSV with a column named **`text`** (or the first text column will be auto-detected):

```csv
text
"The delivery was super fast and packaging was great!"
"Terrible experience, would not recommend."
"It's okay, nothing special about it."
```

---

## 📄 License

This project was built as part of an internship task at **CodeAlpha**.  
Feel free to fork, modify, and build upon it.

---

## 👤 Author

**Prahaspathi**  
GitHub: [@prahaspathi56-ani](https://github.com/prahaspathi56-ani)
