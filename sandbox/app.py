"""
Standalone dev server for the sandbox dashboard.
Run this directly to test without the full api/ structure:
    python sandbox/app.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from api.app import create_app

app = create_app()

if __name__ == '__main__':
    print("[AreaPulse] Sandbox running at http://localhost:5050")
    app.run(debug=True, port=5050, host='0.0.0.0')
