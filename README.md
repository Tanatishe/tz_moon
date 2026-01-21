# REST API справочника Организаций, Зданий и Деятельности

Стек: FastAPI, Pydantic, SQLAlchemy, Alembic, PostgreSQL.

## Разворачивание через Docker

1. Создать `.env` из шаблона и заполнить переменные:
   ```bash
   copy env.example .env
   ```
2. Запуск:
   ```bash
   docker compose up --build
   ```

API: http://localhost:8000  
Документация: http://localhost:8000/docs (Swagger), http://localhost:8000/redoc (ReDoc)

Все запросы требуют заголовок `X-API-Key` (значение — `API_KEY` из `.env`).

## Переменные окружения

Задаются в `.env`. Шаблон: `env.example`.

| Переменная | Описание |
|------------|----------|
| `POSTGRES_USER` | Пользователь PostgreSQL |
| `POSTGRES_PASSWORD` | Пароль PostgreSQL |
| `POSTGRES_DB` | Имя БД |
| `DATABASE_URL` | URL PostgreSQL (async: `postgresql+asyncpg://user:pass@host:port/db`). Для Docker: хост `db`; для локального запуска: `localhost` |
| `API_KEY` | Статический API‑ключ |

## Запуск без Docker

1. PostgreSQL с БД `organizations_db`.
2. Зависимости: `pip install -r requirements.txt`.
3. Создать `.env` при необходимости:
   - `DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/organizations_db`
   - `API_KEY=secret-api-key-123`
4. Миграции и сиды:
   ```bash
   alembic upgrade head
   python -m app.db.seed
   ```
5. Запуск:
   ```bash
   uvicorn main:app --reload
   ```

## Разработка

Установка dev-зависимостей:
```bash
pip install -r requirements-dev.txt
```

- **Ruff:** `ruff check .`
- **MyPy:** `mypy app main.py`
- **Тесты (coverage ≥80%):** `pytest tests/ -v --cov=app --cov=main --cov-report=term-missing --cov-fail-under=80`

Тесты используют SQLite (`aiosqlite`), файл `test_tz_moon.db` создаётся в корне и добавлен в `.gitignore`.

## API

- `GET /organizations/building/{building_id}` — организации в здании
- `GET /organizations/activity/{activity_id}` — организации по виду деятельности (точное совпадение)
- `GET /organizations/search/activity?activity_id=` — организации по виду деятельности с учётом дерева (включая дочерние)
- `GET /organizations/search/name?q=` — поиск организаций по названию
- `GET /organizations/nearby` — организации в радиусе или в прямоугольной области: `latitude`, `longitude`, `radius_km` ИЛИ `min_lat`, `max_lat`, `min_lon`, `max_lon`
- `GET /organizations/{id}` — организация по ID
- `GET /buildings` — список зданий; опционально фильтр по `latitude`, `longitude`, `radius_km` или `min_lat`, `max_lat`, `min_lon`, `max_lon`
- `GET /activities` — список видов деятельности

Уровень вложенности деятельностей ограничен 3 уровнями (0–2).
