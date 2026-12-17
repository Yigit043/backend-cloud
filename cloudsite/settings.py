"""Settings of backend server 2 (Mini Project 4).

A small Django service without a database: it only processes the images it receives.
"""

import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "dev-only-key-not-used-for-anything-secret")
DEBUG = os.environ.get("DJANGO_DEBUG", "0") == "1"
ALLOWED_HOSTS = ["*"]  # the VM is reached by its public IP address

INSTALLED_APPS = ["imagetools"]
MIDDLEWARE = ["django.middleware.common.CommonMiddleware"]
ROOT_URLCONF = "cloudsite.urls"
WSGI_APPLICATION = "cloudsite.wsgi.application"

DATABASES = {}  # no database is needed
USE_TZ = True
TIME_ZONE = "Europe/Istanbul"

# The Flutter app sends the AI image as base64 JSON (about 0.5 MB for 512x512).
DATA_UPLOAD_MAX_MEMORY_SIZE = 20 * 1024 * 1024

# Log every request to the console, so it shows up in "docker logs".
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "formatters": {"simple": {"format": "%(asctime)s %(levelname)s %(name)s: %(message)s"}},
    "handlers": {"console": {"class": "logging.StreamHandler", "formatter": "simple"}},
    "loggers": {"imagetools": {"handlers": ["console"], "level": "INFO"}},
}
