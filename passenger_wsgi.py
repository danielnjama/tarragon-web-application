"""Entry point for cPanel 'Setup Python App' (Passenger). Do not change the name."""
import os
import sys

BASE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE)
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "tarragon.settings")

from django.core.wsgi import get_wsgi_application  # noqa: E402

application = get_wsgi_application()
