"""
Application settings — loaded from environment variables.
All config lives here. Nothing else should read os.environ directly.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# ── Weather APIs ───────────────────────────────────────────────
WEATHER_API_KEY  = os.environ.get('WEATHER_API_KEY', '')
AQICN_TOKEN      = os.environ.get('AQICN_TOKEN', 'demo')

# ── AI ─────────────────────────────────────────────────────────
GROQ_API_KEY     = os.environ.get('GROQ_API_KEY', '')

# ── Database ───────────────────────────────────────────────────
DATABASE_URL     = os.environ.get('DATABASE_URL', '')

# ── App ────────────────────────────────────────────────────────
SECRET_KEY       = os.environ.get('SECRET_KEY', 'ap-dev-key-change-in-prod')
FLASK_ENV        = os.environ.get('FLASK_ENV', 'production')
PORT             = int(os.environ.get('PORT', 5050))

# ── Prediction cache ───────────────────────────────────────────
CACHE_TTL_SECONDS    = 300   # 5 minutes
BRIEFING_CACHE_TTL   = 300   # same cadence as prediction

# ── Risk thresholds ────────────────────────────────────────────
ALERT_LEVELS = {
    'Emergency': 75,
    'Warning':   50,
    'Watch':     25,
    'Forecast':   0,
}

def get_alert_level(score: int) -> str:
    if score >= ALERT_LEVELS['Emergency']: return 'Emergency'
    if score >= ALERT_LEVELS['Warning']:   return 'Warning'
    if score >= ALERT_LEVELS['Watch']:     return 'Watch'
    return 'Forecast'

# ── Static data paths ──────────────────────────────────────────
import pathlib
DATA_DIR               = pathlib.Path(__file__).parent.parent / 'data'
STATIC_DATA_DIR        = DATA_DIR / 'static'
CRITICAL_INFRA_PATH    = STATIC_DATA_DIR / 'critical_infrastructure.json'
SHELTERS_PATH          = STATIC_DATA_DIR / 'shelters.json'
