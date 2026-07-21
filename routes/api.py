"""
REST API routes for the Sentiment Analysis application.
"""
import os
import json
import traceback
from datetime import datetime
from flask import Blueprint, request, jsonify, send_file, current_app
from werkzeug.utils import secure_filename
from models.sentiment_engine import SentimentEngine
from models.emotion_engine import EmotionEngine
from models.dataset_analyzer import DatasetAnalyzer
from utils.database import db, Analysis, BatchJob
from utils.export_utils import export_analyses_csv, export_analyses_pdf, export_batch_csv

api_bp = Blueprint('api', __name__, url_prefix='/api')

sentiment_engine = SentimentEngine()
emotion_engine = EmotionEngine()
dataset_analyzer = DatasetAnalyzer()

ALLOWED_EXTENSIONS = {'csv'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ────────────────────────────────────────────
# Single Text Analysis
# ────────────────────────────────────────────
@api_bp.route('/analyze', methods=['POST'])
def analyze_text():
    data = request.get_json()
    if not data or not data.get('text', '').strip():
        return jsonify({'error': 'No text provided'}), 400

    text = data['text'].strip()
    source = data.get('source', 'Text Input')

    try:
        sent_result = sentiment_engine.analyze(text)
        emo_result = emotion_engine.analyze(text)

        # Save to DB
        record = Analysis(
            text=text[:1000],
            sentiment=sent_result['sentiment'],
            score=sent_result['score'],
            confidence=sent_result['confidence'],
            polarity=sent_result['polarity'],
            subjectivity=sent_result['subjectivity'],
            dominant_emotion=emo_result['dominant_emotion'],
            source=source,
            joy=emo_result['emotions'].get('joy', 0),
            anger=emo_result['emotions'].get('anger', 0),
            sadness=emo_result['emotions'].get('sadness', 0),
            fear=emo_result['emotions'].get('fear', 0),
            surprise=emo_result['emotions'].get('surprise', 0),
            disgust=emo_result['emotions'].get('disgust', 0),
            trust=emo_result['emotions'].get('trust', 0),
            anticipation=emo_result['emotions'].get('anticipation', 0),
        )
        db.session.add(record)
        db.session.commit()

        return jsonify({
            'id': record.id,
            'sentiment': sent_result,
            'emotions': emo_result,
            'saved': True
        })

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ────────────────────────────────────────────
# Batch Dataset Upload
# ────────────────────────────────────────────
@api_bp.route('/batch', methods=['POST'])
def batch_analyze():
    if 'file' not in request.files:
        return jsonify({'error': 'No file uploaded'}), 400

    file = request.files['file']
    source_label = request.form.get('source_label', 'Uploaded Dataset')

    if not file or not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. Please upload a CSV.'}), 400

    filename = secure_filename(file.filename)
    upload_dir = current_app.config['UPLOAD_FOLDER']
    os.makedirs(upload_dir, exist_ok=True)
    filepath = os.path.join(upload_dir, filename)
    file.save(filepath)

    try:
        result = dataset_analyzer.analyze(filepath, source_label)

        dist = result['sentiment_distribution']
        batch = BatchJob(
            filename=filename,
            source_label=source_label,
            total_records=result['total_records'],
            positive_count=dist.get('Positive', 0),
            negative_count=dist.get('Negative', 0),
            neutral_count=dist.get('Neutral', 0),
            average_score=result['average_score'],
            results_json=json.dumps(result['results'][:200])  # store top 200
        )
        db.session.add(batch)
        db.session.commit()
        result['job_id'] = batch.id

        return jsonify(result)

    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500


# ────────────────────────────────────────────
# Analysis History
# ────────────────────────────────────────────
@api_bp.route('/history', methods=['GET'])
def get_history():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 20, type=int)
    sentiment_filter = request.args.get('sentiment', None)
    source_filter = request.args.get('source', None)

    query = Analysis.query
    if sentiment_filter:
        query = query.filter_by(sentiment=sentiment_filter)
    if source_filter:
        query = query.filter_by(source=source_filter)

    query = query.order_by(Analysis.created_at.desc())
    paginated = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify({
        'records': [r.to_dict() for r in paginated.items],
        'total': paginated.total,
        'pages': paginated.pages,
        'current_page': page,
        'per_page': per_page
    })


# ────────────────────────────────────────────
# Trend Data
# ────────────────────────────────────────────
@api_bp.route('/trends', methods=['GET'])
def get_trends():
    records = Analysis.query.order_by(Analysis.created_at.asc()).all()
    if not records:
        return jsonify({'labels': [], 'scores': [], 'sentiments': []})

    labels = [r.created_at.strftime('%m/%d %H:%M') for r in records]
    scores = [r.score for r in records]
    sentiments = [r.sentiment for r in records]

    # Sentiment distribution over time (grouped by day)
    from collections import defaultdict
    daily = defaultdict(lambda: {'Positive': 0, 'Negative': 0, 'Neutral': 0})
    for r in records:
        day = r.created_at.strftime('%Y-%m-%d')
        daily[day][r.sentiment] += 1

    return jsonify({
        'labels': labels,
        'scores': scores,
        'sentiments': sentiments,
        'daily': {
            'days': sorted(daily.keys()),
            'positive': [daily[d]['Positive'] for d in sorted(daily.keys())],
            'negative': [daily[d]['Negative'] for d in sorted(daily.keys())],
            'neutral': [daily[d]['Neutral'] for d in sorted(daily.keys())],
        }
    })


# ────────────────────────────────────────────
# Summary Stats
# ────────────────────────────────────────────
@api_bp.route('/stats', methods=['GET'])
def get_stats():
    total = Analysis.query.count()
    pos = Analysis.query.filter_by(sentiment='Positive').count()
    neg = Analysis.query.filter_by(sentiment='Negative').count()
    neu = Analysis.query.filter_by(sentiment='Neutral').count()

    scores = [r.score for r in Analysis.query.all()]
    avg_score = round(sum(scores) / len(scores), 4) if scores else 0

    # Emotion averages
    emotions = ['joy', 'anger', 'sadness', 'fear', 'surprise', 'disgust', 'trust', 'anticipation']
    emotion_avgs = {}
    for e in emotions:
        vals = [getattr(r, e) for r in Analysis.query.all()]
        emotion_avgs[e] = round(sum(vals) / max(len(vals), 1) * 100, 2)

    batch_count = BatchJob.query.count()
    batch_total = db.session.query(db.func.sum(BatchJob.total_records)).scalar() or 0

    return jsonify({
        'total_analyses': total,
        'positive': pos,
        'negative': neg,
        'neutral': neu,
        'average_score': avg_score,
        'emotion_averages': emotion_avgs,
        'batch_jobs': batch_count,
        'batch_total_records': int(batch_total),
    })


# ────────────────────────────────────────────
# Source Comparison
# ────────────────────────────────────────────
@api_bp.route('/compare', methods=['GET'])
def compare_sources():
    sources = db.session.query(Analysis.source).distinct().all()
    sources = [s[0] for s in sources]

    comparison = {}
    for src in sources:
        records = Analysis.query.filter_by(source=src).all()
        pos = sum(1 for r in records if r.sentiment == 'Positive')
        neg = sum(1 for r in records if r.sentiment == 'Negative')
        neu = sum(1 for r in records if r.sentiment == 'Neutral')
        total = len(records)
        comparison[src] = {
            'total': total,
            'positive': pos,
            'negative': neg,
            'neutral': neu,
            'avg_score': round(sum(r.score for r in records) / max(total, 1), 4)
        }

    return jsonify({'sources': sources, 'comparison': comparison})


# ────────────────────────────────────────────
# Export Endpoints
# ────────────────────────────────────────────
@api_bp.route('/export/csv', methods=['GET'])
def export_csv():
    records = [r.to_dict() for r in
               Analysis.query.order_by(Analysis.created_at.desc()).limit(1000).all()]
    buf = export_analyses_csv(records)
    return send_file(buf, mimetype='text/csv',
                     as_attachment=True,
                     download_name=f'sentiment_analysis_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')


@api_bp.route('/export/pdf', methods=['GET'])
def export_pdf():
    records = [r.to_dict() for r in
               Analysis.query.order_by(Analysis.created_at.desc()).limit(500).all()]
    total = len(records)
    pos = sum(1 for r in records if r['sentiment'] == 'Positive')
    neg = sum(1 for r in records if r['sentiment'] == 'Negative')
    neu = sum(1 for r in records if r['sentiment'] == 'Neutral')
    scores = [r['score'] for r in records]
    avg = round(sum(scores) / max(total, 1), 4)

    summary = {'total': total, 'positive': pos, 'negative': neg,
                'neutral': neu, 'avg_score': avg}
    buf = export_analyses_pdf(records, summary)
    return send_file(buf, mimetype='application/pdf',
                     as_attachment=True,
                     download_name=f'sentiment_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf')


@api_bp.route('/export/batch_csv/<int:job_id>', methods=['GET'])
def export_batch(job_id):
    job = BatchJob.query.get_or_404(job_id)
    results = json.loads(job.results_json or '[]')
    buf = export_batch_csv(results)
    return send_file(buf, mimetype='text/csv',
                     as_attachment=True,
                     download_name=f'batch_{job.source_label}_{datetime.now().strftime("%Y%m%d")}.csv')


# ────────────────────────────────────────────
# Batch History
# ────────────────────────────────────────────
@api_bp.route('/batch/history', methods=['GET'])
def batch_history():
    jobs = BatchJob.query.order_by(BatchJob.created_at.desc()).limit(20).all()
    return jsonify([j.to_dict() for j in jobs])


@api_bp.route('/batch/<int:job_id>', methods=['GET'])
def get_batch(job_id):
    job = BatchJob.query.get_or_404(job_id)
    data = job.to_dict()
    data['results'] = json.loads(job.results_json or '[]')
    return jsonify(data)
