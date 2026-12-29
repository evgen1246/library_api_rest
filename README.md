# Library API

REST API для управления библиотекой (дипломный проект).
Стек: Python 3.12, Django, DRF, PostgreSQL, JWT (SimpleJWT), Poetry, Docker.

## Структура проекта

    library_api_rest/
    ├── library_api_rest/   # настройки проекта (settings, urls)
    ├── library/            # приложение (models, serializers, views, tests)
    ├── Dockerfile
    ├── docker-compose.yml
    ├── pyproject.toml
    ├── poetry.lock
    ├── .env.example
    └── README.md

## Запуск (Docker)

1. Создайте `.env` на основе шаблона:

    cp .env.example .env

2. Запустите контейнеры:

    docker compose up --build -d

3. Примените миграции и создайте администратора:

    docker compose exec web python manage.py migrate
    docker compose exec web python manage.py createsuperuser

## Доступные адреса

- Swagger UI: http://127.0.0.1:8000/api/docs/
- OpenAPI схема: http://127.0.0.1:8000/api/schema/
- Админка: http://127.0.0.1:8000/admin/

## Основные эндпоинты

- `POST /api/register/` — регистрация
- `POST /api/token/` — получение JWT (access/refresh)
- `POST /api/token/refresh/` — обновление токена
- `GET /api/users/me/` — текущий пользователь
- `GET, POST /api/authors/` — список / создание авторов
- `GET, POST /api/books/` — список / создание книг (поиск: `?search=`, фильтры: `?genre=`, `?year_min=`, `?author=`)
- `GET, POST /api/issues/` — выдачи книг
- `POST /api/issues/{id}/return/` — возврат книги
- `GET /api/issues/my/` — мои выдачи

## Права доступа

- **reader** (читатель): чтение книг/авторов, просмотр своих выдач.
- **librarian** (библиотекарь): создание/редактирование/удаление книг и авторов, выдача и возврат книг.

## Тесты и линтер

    docker compose exec web python manage.py test library
    docker compose exec web flake8 library library_api_rest