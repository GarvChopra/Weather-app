"""
/api/weather/briefing?role=gov|ngo
===================================
THE key new endpoint — converts predictions into role-specific
operational intelligence ready for widget consumption.

Flow:
  1. Run/cache prediction via core/engine.py
  2. Run ImpactEngine    → infrastructure or humanitarian impact
  3. Run RecommendationEngine → priority area + actions
  4. Return structured briefing JSON
"""
import time
import threading
from flask import Blueprint, jsonify, request, session
from intelligence import ImpactEngine, RecommendationEngine
from config.settings import (
    GROQ_API_KEY, DATABASE_URL,
    BRIEFING_CACHE_TTL, get_alert_level,
)
from config.settings import AQICN_TOKEN as AQI_TOKEN

briefing_bp = Blueprint('briefing', __name__)

_impact_engine = ImpactEngine()
_rec_engine    = RecommendationEngine()

# ── Briefing cache (keyed by lat,lng,role) ─────────────────────
_briefing_cache: dict = {}


def _get_issues():
    if DATABASE_URL:
        try:
            from core.engine import fetch_issues_from_postgres
            return fetch_issues_from_postgres(DATABASE_URL)
        except Exception:
            pass
    return []


def _get_prediction(lat, lng, rain_override=0):
    """Run or return cached prediction."""
    from api.routes.predict import _cache, _cache_key, _run_prediction, _mock_issues
    key    = _cache_key(lat, lng, rain_override)
    cached = _cache.get(key)
    if cached and (time.time() - cached[1] < BRIEFING_CACHE_TTL):
        return cached[0], None
    issues = _get_issues() or _mock_issues()
    result, err = _run_prediction(issues, lat=lat, lng=lng, rain_override=rain_override)
    if result:
        _cache[key] = (result, time.time())
    return result, err


@briefing_bp.route('/api/weather/briefing', methods=['GET'])
def weather_briefing():
    """
    GET /api/weather/briefing?role=gov&lat=28.65&lng=77.23

    Query params:
      role  : gov | ngo  (default: gov)
      lat   : float      (default: officer session lat or Delhi centre)
      lng   : float      (default: officer session lng or Delhi centre)

    Returns:
      {
        "role": "gov",
        "briefing": {
          "priority_area":     "Chandni Chowk",
          "alert_level":       "Warning",
          "confidence":        93,
          "preparation_hours": 4.5,
          "top_hazard":        "label_flood",
          "top_score":         74,
          "actions":           ["Deploy DJB drainage teams", ...],
          "impact": {
            "roads_affected":    12,
            "hospitals_at_risk":  2,
            "departments_needed": ["DJB", "BSES"]
          },
          "areas": [
            {"area": "Chandni Chowk", "risk": 74, "alert_level": "Warning", ...},
            ...
          ]
        },
        "weather": { ... },
        "generated_at": "2026-07-08T10:31:00"
      }
    """
    role = request.args.get('role', 'gov').lower()
    if role not in ('gov', 'ngo', 'citizen'):
        return jsonify({'error': 'role must be gov, ngo, or citizen'}), 400

    lat = float(request.args.get('lat') or session.get('lat', 28.6139))
    lng = float(request.args.get('lng') or session.get('lng', 77.2090))

    # Cache check
    bkey   = f"{lat:.4f},{lng:.4f}:{role}"
    cached = _briefing_cache.get(bkey)
    if cached and (time.time() - cached[1] < BRIEFING_CACHE_TTL):
        return jsonify(cached[0])

    # Run prediction
    prediction, err = _get_prediction(lat, lng)
    if err or not prediction:
        return jsonify({'error': err or 'Prediction unavailable'}), 500

    areas = prediction.get('areas', [])

    # Compute impact and recommendations
    impact     = _impact_engine.compute(areas, role=role)
    briefing   = _rec_engine.recommend(areas, impact, role=role)

    response = {
        'role':          role,
        'briefing':      briefing,
        'weather':       prediction.get('weather', {}),
        'generated_at':  prediction.get('generated_at', ''),
        'from_cache':    False,
    }

    _briefing_cache[bkey] = (response, time.time())
    return jsonify(response)


@briefing_bp.route('/api/weather/briefing/all-roles', methods=['GET'])
def briefing_all_roles():
    """
    Dev/admin endpoint. Returns briefings for all roles at once.
    Useful for testing widget rendering without switching roles.
    GET /api/weather/briefing/all-roles?lat=28.65&lng=77.23
    """
    lat = float(request.args.get('lat', 28.6139))
    lng = float(request.args.get('lng', 77.2090))

    prediction, err = _get_prediction(lat, lng)
    if err or not prediction:
        return jsonify({'error': err or 'Prediction unavailable'}), 500

    areas    = prediction.get('areas', [])
    result   = {}
    for role in ('gov', 'ngo'):
        impact   = _impact_engine.compute(areas, role=role)
        briefing = _rec_engine.recommend(areas, impact, role=role)
        result[role] = briefing

    return jsonify({'roles': result, 'generated_at': prediction.get('generated_at', '')})
