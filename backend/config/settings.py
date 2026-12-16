"""Local Django settings for the side-by-side migration."""

import os
from urllib.parse import unquote, urlsplit

from django.core.exceptions import ImproperlyConfigured

DEBUG = os.environ.get("DJANGO_DEBUG", "").strip().lower() in {"1", "true", "yes", "on"}
SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "")
if not SECRET_KEY.strip():
    if not DEBUG:
        raise ImproperlyConfigured("Set DJANGO_SECRET_KEY when DJANGO_DEBUG is off.")
    SECRET_KEY = "django-insecure-firebreak-local-development-only"

TIME_ZONE = "UTC"
USE_TZ = True
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

ALLOWED_HOSTS = ["127.0.0.1", "localhost", "[::1]"]
ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

db = urlsplit(
    os.environ.get(
        "DATABASE_URL",
        "postgresql://firebreak:firebreak@127.0.0.1:55432/firebreak_django",
    )
)
if (
    db.scheme not in {"postgres", "postgresql", "postgresql+asyncpg"}
    or db.hostname not in {"127.0.0.1", "localhost"}
    or db.path != "/firebreak_django"
    or db.query
    or db.fragment
):
    raise ImproperlyConfigured(
        "Use the local firebreak_django database. Unset DATABASE_URL to use "
        "the development database in backend/compose.yaml."
    )

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": "firebreak_django",
        "HOST": db.hostname,
        "PORT": db.port if db.port is not None else 5432,
        "USER": unquote(db.username or ""),
        "PASSWORD": unquote(db.password or ""),
        "OPTIONS": {"connect_timeout": 3},
    }
}
