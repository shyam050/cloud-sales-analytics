"""
Entry point for local development and for Gunicorn in production.

Local dev:  python run.py
Production: gunicorn -w 4 -b 0.0.0.0:8000 run:app
"""

from dotenv import load_dotenv
load_dotenv()

from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
