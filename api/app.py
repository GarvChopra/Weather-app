"""
Flask application factory.
Registers all route blueprints.
"""
import os
import sys

# Ensure project root is importable
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from config.settings import SECRET_KEY, FLASK_ENV


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder=os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'sandbox', 'templates'   # dev preview only
        ),
        static_folder=os.path.join(
            os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
            'widgets'
        ),
        static_url_path='/widgets',
    )
    app.secret_key = SECRET_KEY

    # ── Register blueprints ────────────────────────────────────
    from api.routes.briefing import briefing_bp
    from api.routes.predict  import predict_bp
    from api.routes.health   import health_bp

    app.register_blueprint(briefing_bp)
    app.register_blueprint(predict_bp)
    app.register_blueprint(health_bp)

    # ── CORS headers for widget embed ──────────────────────────
    @app.after_request
    def add_cors(response):
        response.headers['Access-Control-Allow-Origin']  = '*'
        response.headers['Access-Control-Allow-Headers'] = 'Content-Type'
        return response

    print(f"[AreaPulse] App created — env={FLASK_ENV}")
    return app
