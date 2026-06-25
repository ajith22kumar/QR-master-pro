"""
run.py
Entry point for running QRMaster Pro locally.

    $ flask db upgrade      # apply migrations (first run)
    $ python run.py         # start the dev server

For production, use Gunicorn instead, e.g.:
    $ gunicorn -w 4 -b 0.0.0.0:8000 "run:app"
"""

import os
from app import create_app

app = create_app(os.environ.get("FLASK_CONFIG", "development"))

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=app.config.get("DEBUG", True))
