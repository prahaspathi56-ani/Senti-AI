"""
Page routes — serve HTML templates.
"""
from flask import Blueprint, render_template

pages_bp = Blueprint('pages', __name__)


@pages_bp.route('/')
def index():
    return render_template('index.html')


@pages_bp.route('/dataset')
def dataset():
    return render_template('dataset.html')


@pages_bp.route('/history')
def history():
    return render_template('history.html')


@pages_bp.route('/reports')
def reports():
    return render_template('reports.html')
