# Python Backend Lab

A production-minded FastAPI backend starter focused on API design, persistence, validation, automated tests, and containerized local development.

## Stack

- Python 3.11+
- FastAPI and Pydantic
- SQLAlchemy 2.x
- PostgreSQL in Docker Compose; SQLite is the local default
- Pytest and Ruff
- Docker

## Implemented

- [x] Versioned task CRUD API
- [x] SQLAlchemy persistence with configurable DATABASE_URL
- [x] Request/response validation and consistent 404 handling
- [x] Isolated API tests using in-memory SQLite
- [x] Dockerfile and PostgreSQL Compose environment
- [x] GitHub Actions lint and test workflow
- [ ] Alembic migrations
- [ ] Authentication and authorization
- [ ] PostgreSQL-backed integration tests

## Run locally

```bash
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

The API is available at http://localhost:8000 and interactive docs at http://localhost:8000/docs.

## Run with PostgreSQL

```bash
docker compose up --build
```

The Compose API uses PostgreSQL through DATABASE_URL. For local development without Docker, SQLite is used by default.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /health | Liveness check |
| POST | /api/v1/tasks | Create task |
| GET | /api/v1/tasks | List tasks |
| GET | /api/v1/tasks/{id} | Get task |
| PATCH | /api/v1/tasks/{id} | Update task |
| DELETE | /api/v1/tasks/{id} | Delete task |

## Quality checks

```bash
ruff check .
pytest
```

## Production note

The current starter uses SQLAlchemy metadata creation for the demo. Add and run versioned Alembic migrations before deploying schema changes to production.

## License

MIT
