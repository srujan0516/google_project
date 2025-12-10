"""
WSGI application entry point for production deployment
Use with: gunicorn wsgi:app
"""

import os
from dotenv import load_dotenv

load_dotenv()

from app import create_app

app = create_app(os.environ.get('FLASK_ENV', 'production'))

if __name__ == "__main__":
    app.run()
