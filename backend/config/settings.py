import os
import secrets
from pathlib import Path

from .database import postgres_config

BASE_DIR = Path(__file__).resolve().parent.parent
PUBLIC_MODE = os.environ.get("DATASLEUTH_PUBLIC_MODE", "0") == "1"
ON_VERCEL = os.environ.get("VERCEL") == "1"
DEBUG = os.environ.get("DJANGO_DEBUG", "0" if PUBLIC_MODE else "1") == "1"
configured_secret = os.environ.get("DJANGO_SECRET_KEY")
if not DEBUG and (not configured_secret or len(configured_secret) < 50):
    raise RuntimeError(
        "Set a strong DJANGO_SECRET_KEY of at least 50 characters before disabling development mode."
    )
SECRET_KEY = configured_secret or secrets.token_urlsafe(64)
ALLOWED_HOSTS = os.environ.get(
    "DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1,testserver"
).split(",")
if ON_VERCEL:
    ALLOWED_HOSTS = [
        value
        for value in (
            os.environ.get("VERCEL_URL"),
            os.environ.get("VERCEL_BRANCH_URL"),
            os.environ.get("VERCEL_PROJECT_PRODUCTION_URL"),
        )
        if value
    ] + os.environ.get("DJANGO_ALLOWED_HOSTS", "").split(",")
INSTALLED_APPS = [
    "django.contrib.contenttypes",
    "django.contrib.auth",
    "rest_framework",
    "datasets",
]
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "datasets.middleware.LocalAPIGuard",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
DATABASES = {
    "default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "db.sqlite3"}
}
if os.environ.get("DATABASE_URL"):
    DATABASES["default"] = postgres_config(os.environ["DATABASE_URL"])
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
USE_TZ = True
TIME_ZONE = "UTC"
SESSION_ENGINE = "django.contrib.sessions.backends.signed_cookies"
SESSION_COOKIE_NAME = "datasleuth_session"
SESSION_COOKIE_AGE = 86400
SESSION_SAVE_EVERY_REQUEST = True
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = "Strict"
SESSION_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_SECURE = not DEBUG
CSRF_COOKIE_HTTPONLY = True
CSRF_COOKIE_SAMESITE = "Strict"
SECURE_SSL_REDIRECT = not DEBUG
SECURE_HSTS_SECONDS = 31536000 if not DEBUG else 0
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_REFERRER_POLICY = "no-referrer"
X_FRAME_OPTIONS = "DENY"
DATASET_TTL_SECONDS = 86400
FILE_STORAGE = os.environ.get("DATASLEUTH_FILE_STORAGE", "filesystem")
if FILE_STORAGE not in ("filesystem", "database"):
    raise RuntimeError("Invalid DATASLEUTH_FILE_STORAGE.")
if ON_VERCEL:
    if (
        DEBUG
        or not PUBLIC_MODE
        or FILE_STORAGE != "database"
        or not os.environ.get("DATABASE_URL")
    ):
        raise RuntimeError(
            "Hosted deployment requires private public-mode PostgreSQL storage and debug disabled."
        )
    SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
MAX_STORAGE_BYTES = 100 * 1024 * 1024
MAX_PUBLIC_DATASETS = 20
MAX_VISITOR_DATASETS = 3
PUBLIC_REQUESTS_PER_MINUTE = 600
PUBLIC_PROCESSING_PER_MINUTE = 30
CRON_SECRET = os.environ.get("CRON_SECRET", "")
LOGGING = {
    "version": 1,
    "disable_existing_loggers": False,
    "handlers": {"console": {"class": "logging.StreamHandler"}},
    "loggers": {
        "datasleuth": {
            "handlers": ["console"],
            "level": os.environ.get("DATASLEUTH_LOG_LEVEL", "WARNING"),
            "propagate": False,
        }
    },
}
MAX_UPLOAD_BYTES = int(os.environ.get("DATASLEUTH_MAX_UPLOAD_BYTES", 20 * 1024 * 1024))
MAX_ROWS = int(os.environ.get("DATASLEUTH_MAX_ROWS", 100000))
MAX_COLUMNS = int(os.environ.get("DATASLEUTH_MAX_COLUMNS", 200))
MAX_CELLS = int(os.environ.get("DATASLEUTH_MAX_CELLS", 1000000))
MAX_OUTPUT_BYTES = int(
    os.environ.get("DATASLEUTH_MAX_OUTPUT_BYTES", 3 * MAX_UPLOAD_BYTES)
)
MAX_VERSIONS = int(os.environ.get("DATASLEUTH_MAX_VERSIONS", 100))
MAX_DOWNLOAD_BYTES = 4 * 1024 * 1024
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_BYTES + 65536
FILE_UPLOAD_MAX_MEMORY_SIZE = 1024 * 1024
DATA_UPLOAD_MAX_NUMBER_FILES = 1
DATA_UPLOAD_MAX_NUMBER_FIELDS = 20
PRIVATE_STORAGE = Path(
    os.environ.get("DATASLEUTH_STORAGE", str(BASE_DIR.parent / "storage"))
)
REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": ["datasets.access.VisitorAuthentication"],
    "DEFAULT_PERMISSION_CLASSES": ["datasets.access.VisitorPermission"],
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "EXCEPTION_HANDLER": "datasets.errors.exception_handler",
    "UNAUTHENTICATED_USER": None,
}
