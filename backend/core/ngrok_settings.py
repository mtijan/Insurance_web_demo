"""Opt-in trial settings for exposing local dev servers behind an ngrok HTTPS tunnel."""
import os
from pathlib import Path

from django.core.exceptions import ImproperlyConfigured
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env.ngrok.local", override=False)

if os.environ.get("KEVIN_NGROK_USE_LOCAL_PG") == "1":
    from .local_postgres_settings import *  # noqa: E402,F403
else:
    from .settings import *  # noqa: E402,F403


def _csv_env(name: str) -> list[str]:
    raw = os.environ.get(name, "")
    return [item.strip() for item in raw.split(",") if item.strip()]


def _required_env(name: str) -> str:
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(f"Required ngrok environment variable: {name}")
    return value


SECRET_KEY = _required_env("DJANGO_SECRET_KEY")
if len(SECRET_KEY) < 50:
    raise ImproperlyConfigured("DJANGO_SECRET_KEY for ngrok mode must be at least 50 characters.")

DEBUG = os.environ.get("KEVIN_NGROK_DEBUG", "0") == "1"

if os.environ.get("KEVIN_NGROK_USE_LOCAL_PG") != "1":
    DATABASES = {
        "default": {
            "ENGINE": "django.db.backends.sqlite3",
            "NAME": _required_env("KEVIN_NGROK_SQLITE_PATH"),
        }
    }
    MEDIA_ROOT = _required_env("KEVIN_NGROK_MEDIA_ROOT")

_extra_hosts = _csv_env("DJANGO_ALLOWED_HOSTS")
if "*" in _extra_hosts:
    raise ImproperlyConfigured("Wildcard host '*' is not permitted in ngrok settings.")
ALLOWED_HOSTS = list(dict.fromkeys([*ALLOWED_HOSTS, *_extra_hosts]))  # noqa: F405

_trusted = _csv_env("DJANGO_TRUSTED_ORIGINS")
CORS_ALLOWED_ORIGINS = list(dict.fromkeys([*CORS_ALLOWED_ORIGINS, *_trusted]))  # noqa: F405
CSRF_TRUSTED_ORIGINS = CORS_ALLOWED_ORIGINS

ENABLE_AUTH_THROTTLE = True
REST_FRAMEWORK = {  # noqa: F405
    **REST_FRAMEWORK,  # noqa: F405
    "DEFAULT_RENDERER_CLASSES": ("rest_framework.renderers.JSONRenderer",),
}

SECURE_SSL_REDIRECT = False
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
_https_cookies = os.environ.get("KEVIN_NGROK_HTTPS_COOKIES", "1") == "1"
AUTH_COOKIE_SECURE = _https_cookies
SESSION_COOKIE_SECURE = _https_cookies
CSRF_COOKIE_SECURE = _https_cookies
CSRF_COOKIE_HTTPONLY = True
