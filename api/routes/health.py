"""Health check routes."""
import os
from flask import Blueprint, jsonify
from config.settings import WEATHER_API_KEY, GROQ_API_KEY, DATABASE_URL

health_bp = Blueprint('health', __name__)

@health_bp.route('/api/health', methods=['GET'])
def health():
    return jsonify({
        'status': 'ok',
        'weather_api': bool(WEATHER_API_KEY),
        'groq_api':    bool(GROQ_API_KEY),
        'database':    bool(DATABASE_URL),
    })

@health_bp.route('/', methods=['GET'])
def index():
    """Dev sandbox — serves existing index.html for testing."""
    from flask import render_template
    try:
        return render_template('index.html')
    except Exception:
        return jsonify({'status': 'ok', 'message': 'AreaPulse Disaster Intelligence Engine'}), 200
