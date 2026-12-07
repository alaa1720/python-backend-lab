"""FastAPI application entry point."""

from contextlib import asynccontextmanager
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Response, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from .database import Base, engine, get_session
from .models import Task
from .schemas import TaskCreate, TaskRead, TaskUpdate


@asynccontextmanager
async def lifespan(_: FastAPI):
    # For this learning starter only. Production deployments should use Alembic migrations.
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Python Backend Lab", version="0.1.0", lifespan=lifespan)


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/tasks", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(payload: TaskCreate, session: Session = Depends(get_session)) -> Any:
    task = Task(title=payload.title.strip(), description=payload.description)
    if not task.title:
        raise HTTPException(status_code=422, detail="Title cannot be blank")
    session.add(task)
    session.commit()
    session.refresh(task)
    return task


@app.get("/api/v1/tasks", response_model=list[TaskRead])
def list_tasks(session: Session = Depends(get_session)) -> Any:
    return session.scalars(select(Task).order_by(Task.id)).all()


@app.get("/api/v1/tasks/{task_id}", response_model=TaskRead)
def get_task(task_id: int, session: Session = Depends(get_session)) -> Any:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.patch("/api/v1/tasks/{task_id}", response_model=TaskRead)
def update_task(
    task_id: int, payload: TaskUpdate, session: Session = Depends(get_session)
) -> Any:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    changes = payload.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if field == "title" and value is not None:
            value = value.strip()
            if not value:
                raise HTTPException(status_code=422, detail="Title cannot be blank")
        setattr(task, field, value)
    session.commit()
    session.refresh(task)
    return task


@app.delete("/api/v1/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int, session: Session = Depends(get_session)) -> Response:
    task = session.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    session.delete(task)
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
