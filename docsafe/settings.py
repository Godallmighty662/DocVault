from pathlib import Path
from django.core.management.utils import get_random_secret_key
from django.db.backends.mysql.base import DatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures

BASE_DIR = Path(__file__).resolve().parent.parent
key_file = BASE_DIR / 'secret.key'
if not key_file.exists():
    key_file.write_text(get_random_secret_key())
SECRET_KEY = key_file.read_text()
DEBUG = True  # local demo only
ALLOWED_HOSTS = ['localhost', '127.0.0.1']

# XAMPP ships MariaDB 10.4, older than Django 5.2 supports.
# Remove these two lines if you use MariaDB 10.5+ or MySQL 8.
DatabaseWrapper.check_database_version_supported = lambda self: None
DatabaseFeatures.can_return_columns_from_insert = False

INSTALLED_APPS = ['django.contrib.auth', 'django.contrib.contenttypes', 'django.contrib.sessions',
                  'django.contrib.messages', 'django.contrib.staticfiles', 'vault']
MIDDLEWARE = [f'django.{m}' for m in (
    'middleware.security.SecurityMiddleware', 'contrib.sessions.middleware.SessionMiddleware',
    'middleware.common.CommonMiddleware', 'middleware.csrf.CsrfViewMiddleware',
    'contrib.auth.middleware.AuthenticationMiddleware', 'contrib.messages.middleware.MessageMiddleware',
    'middleware.clickjacking.XFrameOptionsMiddleware')]
ROOT_URLCONF = 'docsafe.urls'
TEMPLATES = [{'BACKEND': 'django.template.backends.django.DjangoTemplates',
    'DIRS': [BASE_DIR / 'templates'], 'APP_DIRS': True,
    'OPTIONS': {'context_processors': [
        'django.template.context_processors.request',
        'django.contrib.auth.context_processors.auth',
        'django.contrib.messages.context_processors.messages']}}]
DATABASES = {'default': {'ENGINE': 'django.db.backends.mysql', 'NAME': 'docsafe_django',
    'USER': 'root', 'PASSWORD': '', 'HOST': '127.0.0.1', 'PORT': '3306'}}
AUTH_PASSWORD_VALIDATORS = [{'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'}]
DEFAULT_AUTO_FIELD = 'django.db.models.AutoField'
LOGIN_URL = '/'
TIME_ZONE = 'Asia/Kolkata'
USE_TZ = True
STATIC_URL = 'static/'
STATICFILES_DIRS = [BASE_DIR / 'static']
MEDIA_ROOT = BASE_DIR / 'private_uploads'  # never served directly

# Email reminders: fill in your SMTP details
EMAIL_HOST = 'localhost'
EMAIL_PORT = 25
EMAIL_HOST_USER = ''
EMAIL_HOST_PASSWORD = ''
EMAIL_USE_TLS = False
DEFAULT_FROM_EMAIL = 'docsafe@example.com'
