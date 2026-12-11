"""Settings for the World Cities Django project.

The site is a read-only view of data/world-cities.csv: no database, no sessions, no auth.
`python3 manage.py build_static` renders every page into site/, which is what Shadw and Vercel serve.
"""
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SITE_ORIGIN = "https://world-cities.shadw.app"
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-not-a-secret-the-site-holds-no-secrets")
DEBUG = os.environ.get("DJANGO_DEBUG", "") == "1"
ALLOWED_HOSTS = ["localhost", "127.0.0.1", "testserver", "world-cities.shadw.app"]
INSTALLED_APPS = ["django.contrib.staticfiles", "cities"]
MIDDLEWARE = ["django.middleware.security.SecurityMiddleware", "django.middleware.common.CommonMiddleware"]
ROOT_URLCONF = "worldcities.urls"
TEMPLATES = [{"BACKEND": "django.template.backends.django.DjangoTemplates", "APP_DIRS": True, "OPTIONS": {"context_processors": []}}]
WSGI_APPLICATION = "worldcities.wsgi.application"
DATABASES = {}
USE_TZ = True
STATIC_URL = "/assets/"
APPEND_SLASH = False
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
