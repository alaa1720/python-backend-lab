from collections.abc import Generator

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_session
from app.main import app


test_engine = create_engine(
    "sqlite://",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSession = sessionmaker(bind=test_engine, autoflush=False, expire_on_commit=False)


def override_session() -> Generator[Session, None, None]:
    session = TestingSession()
    try:
        yield session
    finally:
        session.close()


Base.metadata.create_all(bind=test_engine)
app.dependency_overrides[get_session] = override_session
client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_task_crud_flow():
    created = client.post("/api/v1/tasks", json={"title": "  Learn FastAPI  "})
    assert created.status_code == 201
    task = created.json()
    assert task["title"] == "Learn FastAPI"

    updated = client.patch(
        f"/api/v1/tasks/{task['id']}", json={"status": "completed"}
    )
    assert updated.status_code == 200
    assert updated.json()["status"] == "completed"

    listed = client.get("/api/v1/tasks")
    assert len(listed.json()) == 1

    deleted = client.delete(f"/api/v1/tasks/{task['id']}")
    assert deleted.status_code == 204


def test_missing_task_returns_404():
    response = client.get("/api/v1/tasks/999999")
    assert response.status_code == 404


def test_blank_title_is_rejected():
    response = client.post("/api/v1/tasks", json={"title": "   "})
    assert response.status_code == 422
