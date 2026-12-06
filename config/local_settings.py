"""Local browser testing with SQLite, even when .env.local has a Neon URL."""
from .test_settings import *  # noqa: F403
from .settings import BASE_DIR

DATABASES = {
    'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'},
}
DEBUG = True
