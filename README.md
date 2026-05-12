# Планировщик задач

Учебный проект 2-го курса по практике «Разработка программных модулей».
Веб-приложение для учёта и распределения задач — FastAPI + SQLite + Jinja2.

- Автор: Магасумов Матвей, группа ИСП(спо), Многопрофильный колледж БГИТУ.
- Задание №2 «Планировщик задач» из методических материалов практики.

## Возможности

- Регистрация и авторизация пользователей (логин/e-mail + пароль, JWT в cookie).
- CRUD задач с заголовком, описанием, приоритетом и статусом.
- Назначение задач другим пользователям системы.
- Отслеживание выполнения через статусы `todo / in_progress / done`.
- Фильтрация списка задач по статусу, приоритету и принадлежности.
- Профиль пользователя со статистикой задач.

## Стек

| Слой | Технология |
|------|------------|
| Язык | Python 3.11+ |
| Сервер | FastAPI + Uvicorn |
| ORM | SQLAlchemy 2 |
| СУБД | SQLite |
| Шаблоны | Jinja2 |
| Аутентификация | python-jose (JWT) + passlib (pbkdf2_sha256) |
| Фронт | HTML5 + чистый CSS (своя дизайн-система) |
| Тесты | pytest + httpx (TestClient) |
| Линтер | ruff |

## Быстрый старт

```bash
git clone https://github.com/MatveyHG32/task-planner.git
cd task-planner

python -m venv .venv
source .venv/bin/activate   # PowerShell:  .venv\Scripts\Activate.ps1

pip install --upgrade pip
pip install -e ".[dev]"

cp .env.example .env

# (опционально) сидируем демо-данных
python -m scripts.seed_demo

uvicorn app.main:app --reload
```

Открой `http://127.0.0.1:8000/`.

Демо-пользователи (после `seed_demo`):

| Логин | Пароль |
|-------|--------|
| `matvey` | `password123` |
| `anna` | `password123` |
| `ivan` | `password123` |

## Структура проекта

```
task-planner/
├── app/
│   ├── main.py                # точка входа FastAPI
│   ├── config.py              # настройки
│   ├── db.py                  # engine + Session
│   ├── templating.py          # Jinja2 + фильтры
│   ├── models/                # SQLAlchemy-модели
│   ├── schemas/               # Pydantic-схемы
│   ├── crud/                  # бизнес-функции
│   ├── auth/                  # хеширование, JWT, зависимости
│   ├── routers/               # маршруты (pages, auth, tasks)
│   ├── templates/             # Jinja2 (welcome, dashboard, формы, …)
│   └── static/css/styles.css  # дизайн-система
├── design/
│   ├── screens/               # PNG скриншоты всех экранов
│   └── figma-spec.md          # спецификация для переноса в Figma
├── docs/
│   └── Отчёт_Практика_1_Магасумов.docx
├── scripts/
│   ├── seed_demo.py           # сидинг демо-данных
│   └── take_screenshots.py    # автоматическая съёмка экранов (Playwright)
├── tests/
│   └── test_smoke.py          # smoke-тесты
├── pyproject.toml
└── README.md
```

## Тесты и линт

```bash
pytest -q
ruff check .
```

## Лицензия и автор

Учебный проект. Автор — Магасумов Матвей.
