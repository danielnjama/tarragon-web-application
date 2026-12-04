"""WSGI entry point. cPanel uses passenger_wsgi.py, which loads this file."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tarragon.settings")

application = get_wsgi_application()
