"""
Local development settings for SPRV Next Gen
"""
from .base import *
import os

# Development settings override
DEBUG = True
ALLOWED_HOSTS = ['localhost', '127.0.0.1', '*.local']

# Database - SQLite for local development
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Alternative: mariadb for local development (uncomment to use)
# DATABASES = {
#     'default': {
#         'ENGINE': 'django.db.backends.mariadb',
#         'NAME': config('DB_NAME', default='sprv_ng'),
#         'USER': config('DB_USER', default='root'),
#         'PASSWORD': config('DB_PASSWORD', default=''),
#         'HOST': config('DB_HOST', default='127.0.0.1'),
#         'PORT': config('DB_PORT', default='3306'),
#     }
# }

# Debug toolbar
# INSTALLED_APPS += ['debug_toolbar', 'django_extensions']
# MIDDLEWARE.insert(0, 'debug_toolbar.middleware.DebugToolbarMiddleware')

INTERNAL_IPS = ['127.0.0.1', 'localhost']

# Email backend for development (prints to console)
EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'

# CORS for local development
CORS_ALLOW_ALL_ORIGINS = True

# Disable some security checks for development
SECURE_SSL_REDIRECT = False
SESSION_COOKIE_SECURE = False
CSRF_COOKIE_SECURE = False
