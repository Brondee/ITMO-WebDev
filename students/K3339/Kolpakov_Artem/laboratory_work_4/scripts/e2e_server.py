"""Изолированный сервер Playwright. Не использует PostgreSQL и пользовательские данные."""
import os
from pathlib import Path
import sys
import tempfile


backend = Path(__file__).resolve().parents[2] / "laboratory_work_3"
sys.path.insert(0, str(backend))
os.environ["DJANGO_SETTINGS_MODULE"] = "config.demo_settings"
os.environ["CORS_ALLOWED_ORIGINS"] = "http://127.0.0.1:15173"

# Отдельный новый файл на каждый запуск. Существующие базы не открываются.
with tempfile.TemporaryDirectory(prefix="itmo-lab4-e2e-") as directory:
    os.environ["DEMO_DB_PATH"] = str(Path(directory) / "e2e.sqlite3")
    import django
    django.setup()
    from django.contrib.auth.models import User
    from django.core.management import call_command

    call_command("migrate", verbosity=0)
    call_command("seed_climbing", verbosity=0)
    User.objects.create_user("e2e_admin", password="Lab4-E2E-9371!", is_staff=True)
    User.objects.create_user("e2e_reader", password="Lab4-E2E-9371!")
    call_command("runserver", "127.0.0.1:18000", use_reloader=False)
