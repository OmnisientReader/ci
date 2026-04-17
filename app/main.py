from __future__ import annotations

import time
from pathlib import Path

from fastapi import Depends, FastAPI, Form, HTTPException, Request, status
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import text
from sqlalchemy.orm import Session

from .config import build_database_url_from_env
from .database import Base, create_db_engine, create_session_factory
from .models import Task

BASE_DIR = Path(__file__).resolve().parent


def wait_for_database(engine, database_url: str, max_attempts: int = 10, delay_seconds: int = 2) -> None:
    """Wait until PostgreSQL is ready. SQLite does not need waiting."""
    if database_url.startswith("sqlite"):
        return

    last_error = None
    for _ in range(max_attempts):
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))
            return
        except Exception as exc:  # pragma: no cover - startup protection for Docker only
            last_error = exc
            time.sleep(delay_seconds)

    if last_error is not None:
        raise last_error


def create_app(database_url: str | None = None) -> FastAPI:
    database_url = database_url or build_database_url_from_env()
    engine = create_db_engine(database_url)
    wait_for_database(engine, database_url)
    SessionLocal = create_session_factory(engine)
    Base.metadata.create_all(bind=engine)

    app = FastAPI(title="Task Tracker", version="1.0.0")
    templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))

    app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
    app.state.engine = engine
    app.state.session_factory = SessionLocal
    app.state.templates = templates

    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    def get_task_or_404(task_id: int, db: Session) -> Task:
        task = db.get(Task, task_id)
        if task is None:
            raise HTTPException(status_code=404, detail="Task not found")
        return task

    @app.get("/health")
    def health() -> dict[str, str]:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    def list_tasks(request: Request, db: Session = Depends(get_db)):
        tasks = db.query(Task).order_by(Task.created_at.desc(), Task.id.desc()).all()
        return templates.TemplateResponse(
            request=request,
            name="index.html",
            context={
                "request": request,
                "tasks": tasks,
                "page_title": "Task Tracker",
            },
        )

    @app.get("/tasks/new", response_class=HTMLResponse)
    def new_task_form(request: Request):
        return templates.TemplateResponse(
            request=request,
            name="task_form.html",
            context={
                "request": request,
                "task": None,
                "page_title": "Новая задача",
                "action_url": "/tasks",
                "submit_label": "Создать",
            },
        )

    @app.post("/tasks")
    def create_task(
        title: str = Form(...),
        description: str = Form(""),
        is_done: bool = Form(False),
        db: Session = Depends(get_db),
    ):
        title = title.strip()
        description = description.strip()
        if not title:
            raise HTTPException(status_code=400, detail="Название задачи не может быть пустым")

        task = Task(title=title, description=description, is_done=is_done)
        db.add(task)
        db.commit()
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    @app.get("/tasks/{task_id}/edit", response_class=HTMLResponse)
    def edit_task_form(task_id: int, request: Request, db: Session = Depends(get_db)):
        task = get_task_or_404(task_id, db)
        return templates.TemplateResponse(
            request=request,
            name="task_form.html",
            context={
                "request": request,
                "task": task,
                "page_title": "Редактирование задачи",
                "action_url": f"/tasks/{task_id}/edit",
                "submit_label": "Обновить",
            },
        )

    @app.post("/tasks/{task_id}/edit")
    def update_task(
        task_id: int,
        title: str = Form(...),
        description: str = Form(""),
        is_done: bool = Form(False),
        db: Session = Depends(get_db),
    ):
        task = get_task_or_404(task_id, db)
        title = title.strip()
        description = description.strip()
        if not title:
            raise HTTPException(status_code=400, detail="Название задачи не может быть пустым")

        task.title = title
        task.description = description
        task.is_done = is_done
        db.commit()
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    @app.post("/tasks/{task_id}/delete")
    def delete_task(task_id: int, db: Session = Depends(get_db)):
        task = get_task_or_404(task_id, db)
        db.delete(task)
        db.commit()
        return RedirectResponse(url="/", status_code=status.HTTP_303_SEE_OTHER)

    return app


app = create_app()
