"""
Production WSGI Entrypoint for AI Cloud & IT Support Assistant.

Compatible with:
- Waitress (Windows production WSGI server):
    waitress-serve --port=5000 wsgi:app
- Gunicorn (Linux production WSGI server):
    gunicorn -w 2 -b 127.0.0.1:5000 wsgi:app
"""

import os
import sys

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

os.environ.setdefault("FLASK_ENV", "production")

from app import app

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")

    # Try production Waitress on Windows if available
    try:
        from waitress import serve
        print(f"Starting production Waitress server on http://{host}:{port} ...")
        serve(app, host=host, port=port, threads=4)
    except ImportError:
        print(f"Waitress not installed; falling back to standard server on http://{host}:{port} (debug=False) ...")
        app.run(host=host, port=port, debug=False)

