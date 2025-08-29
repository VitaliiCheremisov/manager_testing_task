# Manager Testing Task

FastAPI проект с Alembic для управления миграциями базы данных.

## Установка и запуск

### Локально
```bash
# Создание виртуального окружения
python3 -m venv .venv
source .venv/bin/activate

# Установка зависимостей
pip install -r requirements.txt

# Запуск приложения
uvicorn app.main:app --reload
```

### С Docker Compose
```bash
# Запуск сервисов
docker compose up --build

# Приложение будет доступно на http://localhost:8000
# База данных на localhost:5432
# Миграции запускаются автоматически при старте контейнера
```

## Миграции базы данных

### Инициализация Alembic (первый раз)
```bash
# Создание первой миграции
alembic revision --autogenerate -m "Initial migration"

# Применение миграции
alembic upgrade head
```

### Работа с миграциями
```bash
# Создание новой миграции
alembic revision --autogenerate -m "Description of changes"

# Применение всех миграций
alembic upgrade head

# Откат на одну миграцию назад
alembic downgrade -1

# Просмотр текущего состояния
alembic current

# Просмотр истории миграций
alembic history
```

### В Docker контейнере
```bash
# Создание миграции
docker compose exec backend alembic revision --autogenerate -m "Description"

# Применение миграций
docker compose exec backend alembic upgrade head
```

## Структура проекта
```
├── app/
│   ├── __init__.py
│   ├── main.py               # Точка входа FastAPI
│   ├── database.py           # Конфигурация БД (Async SQLAlchemy)
│   ├── controller/
│   │   └── task_controller.py   # HTTP ручки задач
│   ├── service/
│   │   └── task_service.py      # Бизнес-логика задач
│   ├── repository/
│   │   └── task_repository.py   # Доступ к БД
│   ├── models/
│   │   └── task.py              # SQLAlchemy модели
│   └── shemas/
│       └── task.py              # Pydantic-схемы
├── alembic/                  # Миграции
│   ├── env.py                # Конфигурация окружения
│   ├── script.py.mako        # Шаблон миграций
│   └── versions/
│       └── 001_create_tasks_table.py
├── alembic.ini          # Конфигурация Alembic
├── requirements.txt      # Зависимости Python
├── Dockerfile           # Образ для backend
└── docker-compose.yml   # Оркестрация сервисов
```

## API Endpoints

- `GET /health` — проверка состояния приложения
- `POST /v1/task/` — создать задачу
- `GET /v1/task/id/{task_id}` — получить задачу по id
- `GET /v1/task/all` — получить список всех задач
- `PATCH /v1/task/{task_id}` — обновить задачу (описание, статус)
- `DELETE /v1/task/{task_id}` — удалить задачу

## Модели данных

### Task (Задача)
- **id**: UUID - уникальный идентификатор
- **title**: String(255) - название задачи
- **description**: Text - описание задачи (опционально)
- **status**: String(20) - статус задачи (created, in_progress, completed)
- **created_at**: DateTime - время создания
- **updated_at**: DateTime - время последнего обновления

## Тестирование

В проекте есть набор автотестов на pytest: интеграционные тесты API, негативные сценарии, smoke для OpenAPI и юнит-тесты сервиса. Для API-тестов используется in-memory замена `TaskService` через переопределение зависимостей FastAPI, БД не требуется.

### Запуск тестов локально
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
pytest -q
```

Ожидаемый результат на текущей версии: все тесты проходят.

Основные файлы тестов:
- `tests/test_tasks_api.py` — CRUD ручек задач, проверка изменения `updated_at`
- `tests/test_validation.py` — валидация входных данных
- `tests/test_not_found.py` — 404 сценарии
- `tests/test_error_handling.py` — обработка 500 при исключениях сервиса
- `tests/test_openapi.py` — smoke-проверка OpenAPI
- `tests/test_bulk_list.py` — массовое создание и проверка структуры ответа
