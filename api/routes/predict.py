"""
Prediction routes — wraps the existing core/engine.py API.
These routes are the same as the original app.py, reorganised as a Blueprint.

After confirming integration is stable, the original app.py predict routes
can be removed and these used instead.
"""
import time
import threading
from flask import Blueprint, jsonify, request, session
from config.settings import GROQ_API_KEY, DATABASE_URL, CACHE_TTL_SECONDS
from config.settings import AQICN_TOKEN as AQI_TOKEN

predict_bp = Blueprint('predict', __name__)

# ── Per-officer prediction cache ──────────────────────────────
_cache: dict = {}   # {cache_key: (result, timestamp)}


def _cache_key(lat, lng, rain_override=0):
    return f"{lat:.4f},{lng:.4f}:{rain_override}"


def _get_issues():
    """Return issues from Postgres if available, else mock data."""
    if DATABASE_URL:
        try:
            from core.engine import fetch_issues_from_postgres
            return fetch_issues_from_postgres(DATABASE_URL)
        except Exception as e:
            print(f"[db] {e} — using mock issues")
    return _mock_issues()


def _mock_issues():
    """Minimal mock issues for development without a database."""
    return [
        {'id': 1, 'area': 'Chandni Chowk', 'tag': 'sewage',
         'severity': 'high', 'status': 'open', 'timestamp': time.time() - 3600},
        {'id': 2, 'area': 'Rohini', 'tag': 'pothole',
         'severity': 'medium', 'status': 'open', 'timestamp': time.time() - 7200},
    ]


def _run_prediction(issues, lat=None, lng=None, rain_override=0):
    """Run prediction with a 45-second timeout."""
    from core.engine import run_full_prediction
    result = [None]
    error  = [None]

    def worker():
        try:
            result[0] = run_full_prediction(
                issues,
                focus_lat=lat,
                focus_lng=lng,
                rain_override_mm=int(rain_override),
                groq_api_key=GROQ_API_KEY,
                aqi_token=AQI_TOKEN,
            )
        except Exception as e:
            error[0] = str(e)

    t = threading.Thread(target=worker, daemon=True)
    t.start()
    t.join(timeout=45)

    if t.is_alive():
        return None, 'Prediction timed out'
    return result[0], error[0]


@predict_bp.route('/api/predict-for-officer', methods=['POST'])
def predict_for_officer():
    """Location-aware prediction for the logged-in officer."""
    data     = request.get_json(silent=True) or {}
    lat      = float(data.get('lat') or session.get('lat', 28.6139))
    lng      = float(data.get('lng') or session.get('lng', 77.2090))
    override = int(data.get('rain_override_mm', 0))

    key     = _cache_key(lat, lng, override)
    cached  = _cache.get(key)
    if cached and not override and (time.time() - cached[1] < CACHE_TTL_SECONDS):
        r = cached[0]; r['from_cache'] = True; return jsonify(r)

    issues = _get_issues()
    result, err = _run_prediction(issues, lat=lat, lng=lng, rain_override=override)

    if err or not result:
        if cached:
            r = cached[0]; r['from_cache'] = True; r['stale'] = True; return jsonify(r)
        return jsonify({'error': err or 'Prediction failed'}), 500

    _cache[key] = (result, time.time())
    return jsonify(result)


@predict_bp.route('/api/predict', methods=['POST'])
def predict():
    """Generic prediction endpoint (no officer location)."""
    data     = request.get_json(silent=True) or {}
    issues   = data.get('issues') or _get_issues()
    override = int(data.get('rain_override_mm', 0))
    result, err = _run_prediction(issues, rain_override=override)
    if err or not result:
        return jsonify({'error': err or 'Prediction failed'}), 500
    return jsonify(result)


@predict_bp.route('/api/aqi', methods=['GET'])
def aqi():
    try:
        from core.engine import fetch_aqi
        return jsonify(fetch_aqi(AQI_TOKEN))
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@predict_bp.route('/api/areas', methods=['GET'])
def areas():
    try:
        from core.engine import DELHI_AREAS
        return jsonify({'areas': list(DELHI_AREAS.keys())})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
