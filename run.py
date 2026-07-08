"""
Entry point for the AreaPulse Disaster Intelligence Engine.
"""
import os
import sys

# Ensure project root is in path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from api.app import create_app

app = create_app()

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5050))
    debug = os.environ.get('FLASK_ENV', 'production') == 'development'
    print(f"[AreaPulse] Disaster Intelligence Engine starting on port {port}")
    app.run(debug=debug, port=port, host='0.0.0.0')
