# Лабораторная работа 3

Вариант 15 — «Альпинистский клуб». Серверная часть на Django 3.2, Django REST Framework, Djoser и PostgreSQL. В этом же проекте находятся практические работы 3.1 и 3.2.

Клиент Vue.js из ЛР4 находится в соседнем каталоге [laboratory_work_4](../laboratory_work_4/README.md). Для него добавлены CORS, `is_staff` в `/auth/users/me/`, поле `participant_ids` при планировании и атомарный `POST /api/ascents/<id>/complete/` для итогов. Основной профиль PostgreSQL сохранён. Локальные профили `config.demo_settings` и `config.test_settings` позволяют демонстрировать и тестировать приложение на отдельной SQLite.

## Запуск

Команды выполняются из `students/K3339/Kolpakov_Artem/laboratory_work_3`.
Нужны PostgreSQL и Python 3.9 или 3.10: эти версии Python совместимы с Django 3.2 из задания. Python 3.13 для этого проекта не используется.

```bash
python3.10 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

В `.env` задаются имя базы, пользователь, пароль и адрес PostgreSQL. Затем нужно создать базу с тем же именем. Например, для установленного локально PostgreSQL:

```bash
createdb -U postgres -h localhost climbing_lab3
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_climbing
python manage.py runserver
```

При локальном подключении Homebrew на macOS можно указать `DB_USER` равным имени пользователя системы, `DB_HOST=/tmp`, а `DB_PASSWORD` оставить пустым. Тогда базу создают командой `createdb climbing_lab3`.

Файл `.env` с локальными настройками и паролем базы, виртуальное окружение и сгенерированный сайт исключены из Git через `.gitignore`. В репозитории хранится только шаблон настроек `.env.example`.

Адреса после запуска:

- `http://127.0.0.1:8000/api/docs/` — Swagger UI: все ручки и выполнение запросов;
- `http://127.0.0.1:8000/api/schema/` — схема OpenAPI;
- `http://127.0.0.1:8000/admin/` — Django Admin;
- `http://127.0.0.1:8000/api/ascents/` — список восхождений и форма DRF;
- `http://127.0.0.1:8000/api-auth/login/` — вход в браузерный интерфейс DRF;
- `http://127.0.0.1:8000/practice/warriors/` — API практической работы 3.2.

В интерфейсе DRF можно войти через кнопку **Log in**. При запросах из curl используется заголовок `Authorization: Token <токен>`. Регистрация создаёт обычного пользователя: он читает данные. Сотрудник с `is_staff=True` изменяет данные клуба. Суперпользователь, созданный через `createsuperuser`, уже имеет эти права.

В Swagger раскройте раздел `auth`, выберите `POST /auth/token/login/`, нажмите **Try it out**, введите свой логин и пароль и нажмите **Execute**. Скопируйте `auth_token` из ответа, нажмите **Authorize** вверху страницы и введите `Token <скопированный токен>`. После этого можно выполнять запросы остальных разделов. Для записи используйте своего суперпользователя или сотрудника. Для отчёта задайте `date_from=2026-07-01` и `date_to=2026-07-31`. Файлы Swagger установлены локально, доступ к CDN не требуется.

## Практические работы

```bash
python manage.py practice_3_1
```

Команда создаёт семь автовладельцев, шесть машин, семь удостоверений и от одного до трёх владений на человека. Затем выполняет все запросы из заданий 1–3 и печатает результаты. Повторный запуск не дублирует данные. Результат выполненного запуска сохранён в [practical_work_3_1/result.txt](practical_work_3_1/result.txt).

Практика 3.2 реализована в `practical_work_3_2`: добавление и просмотр скилов через `APIView`, вложенные сериализаторы, списки воинов с профессиями/скилами, получение, изменение и удаление воина по ID. Порядок запросов описан в документации.

## Структура кода

| Путь | Что находится внутри |
| --- | --- |
| `config/` | Настройки PostgreSQL, DRF, Djoser и общие URL |
| `climbing/models.py` | Пять моделей из согласованной схемы |
| `climbing/serializers.py` | Поля JSON, проверка дат и повторного участия |
| `climbing/views.py` | CRUD, статистика и отчёт |
| `climbing/queries.py` | Общая фильтрация по периоду |
| `climbing/permissions.py` | Чтение пользователем и изменение сотрудником |
| `climbing/management/commands/seed_climbing.py` | Демонстрационные данные |
| `practical_work_3_1/` | Модели автомобилей и команда с ORM-запросами |
| `practical_work_3_2/` | Модели и API из практики про воинов |

Модели практик находятся в отдельных приложениях и не меняют пять таблиц предметной области. Служебные таблицы пользователей, сессий и токенов создаёт Django.

## Документация MkDocs

Документация добавлена в общий сайт репозитория: [отчёт](../../../../docs/lr3/report.md), [API](../../../../docs/lr3/api.md), [практики](../../../../docs/lr3/practices.md).

Из корня репозитория, после активации окружения:

```bash
mkdocs serve
```

Документация открывается на `http://127.0.0.1:8000/`. Если API уже занимает порт 8000, используйте `mkdocs serve -a 127.0.0.1:8001`.

## Проверка

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py spectacular --file /tmp/itmo-lab3-openapi.yaml --validate --fail-on-warn
python manage.py test
```

Тесты работают на PostgreSQL. Пользователю БД нужно право `CREATEDB`, поскольку Django создаёт и удаляет отдельную базу `test_climbing_lab3`. Основные данные лабораторной тесты не удаляют.

Из корня репозитория можно проверить документацию без изменения сохранённого каталога `site`:

```bash
mkdocs build --strict --site-dir /tmp/itmo-lab3-docs
```
