"""
Flask Application Entry Point
"""
import os
from flask import Flask
from flask_cors import CORS
from config import Config
from utils.database import db
from routes.api import api_bp
from routes.pages import pages_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Create necessary directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['EXPORT_FOLDER'], exist_ok=True)

    # Extensions
    CORS(app)
    db.init_app(app)

    # Blueprints
    app.register_blueprint(api_bp)
    app.register_blueprint(pages_bp)

    # Initialize DB tables
    with app.app_context():
        db.create_all()

    return app


app = create_app()

if __name__ == '__main__':
    print("=" * 55)
    print("  Sentiment Analysis NLP App")
    print("  Local: http://127.0.0.1:5000")
    print("=" * 55)
    app.run(debug=True, host='0.0.0.0', port=5000)
