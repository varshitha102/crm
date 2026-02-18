"""
WSGI entry point for production deployment (Gunicorn)
"""
from app import create_app

application = create_app()
app = application  # Alias for compatibility
