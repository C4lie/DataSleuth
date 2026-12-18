import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DEBUG = os.environ.get('DJANGO_DEBUG', '1') == '1'
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY', 'local-development-only-change-before-hosting')
if not DEBUG and SECRET_KEY == 'local-development-only-change-before-hosting':
    raise RuntimeError('Set DJANGO_SECRET_KEY before disabling development mode.')
ALLOWED_HOSTS = os.environ.get('DJANGO_ALLOWED_HOSTS', 'localhost,127.0.0.1,testserver').split(',')
INSTALLED_APPS = ['django.contrib.contenttypes', 'django.contrib.auth', 'rest_framework', 'datasets']
MIDDLEWARE = ['django.middleware.security.SecurityMiddleware', 'django.middleware.common.CommonMiddleware', 'django.middleware.csrf.CsrfViewMiddleware']
ROOT_URLCONF = 'config.urls'
WSGI_APPLICATION = 'config.wsgi.application'
DATABASES = {'default': {'ENGINE': 'django.db.backends.sqlite3', 'NAME': BASE_DIR / 'db.sqlite3'}}
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'
USE_TZ = True
TIME_ZONE = 'UTC'
MAX_UPLOAD_BYTES = int(os.environ.get('DATASLEUTH_MAX_UPLOAD_BYTES', 20 * 1024 * 1024))
MAX_ROWS = int(os.environ.get('DATASLEUTH_MAX_ROWS', 100000))
MAX_COLUMNS = int(os.environ.get('DATASLEUTH_MAX_COLUMNS', 200))
DATA_UPLOAD_MAX_MEMORY_SIZE = MAX_UPLOAD_BYTES + 65536
FILE_UPLOAD_MAX_MEMORY_SIZE = 1024 * 1024
PRIVATE_STORAGE = Path(os.environ.get('DATASLEUTH_STORAGE', str(BASE_DIR.parent / 'storage')))
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [],
    'DEFAULT_PERMISSION_CLASSES': ['rest_framework.permissions.AllowAny'],
    'DEFAULT_RENDERER_CLASSES': ['rest_framework.renderers.JSONRenderer'],
    'EXCEPTION_HANDLER': 'datasets.errors.exception_handler',
    'UNAUTHENTICATED_USER': None,
}
