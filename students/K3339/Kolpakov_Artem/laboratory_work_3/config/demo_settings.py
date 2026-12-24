"""Необязательный локальный профиль для демонстрации, основная БД — PostgreSQL."""
import os

from .settings import *  # noqa: F403

DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": os.getenv("DEMO_DB_PATH", str(BASE_DIR / "demo.sqlite3")),  # noqa: F405
}}
