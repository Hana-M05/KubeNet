import logging
import os
import time
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import text
from sqlalchemy.exc import OperationalError, SQLAlchemyError
from sqlalchemy.orm import Session

from database import Base, engine, get_db
from models import Task

APP_VERSION = os.getenv("APP_VERSION", "1.0.0")
log = logging.getLogger("uvicorn.error")

# In main.py
app = FastAPI(title="KubeNet Task Manager API", version=APP_VERSION, root_path="/api")

# The browser calls this API from the frontend's origin, so CORS is required.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_methods=["*"],
    allow_headers=["*"],
)


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)


class TaskOut(BaseModel):
    id: int
    title: str
    created_at: datetime

    model_config = {"from_attributes": True}


@app.on_event("startup")
def init_db():
    """Create the tasks table. Retries so the backend survives starting before the DB."""
    for attempt in range(1, 11):
        try:
            Base.metadata.create_all(bind=engine)
            log.info("Database initialised")
            return
        except OperationalError as exc:
            log.warning("DB not ready (attempt %d/10): %s", attempt, exc.orig)
            time.sleep(3)
    log.error("Could not reach the database; API returns 503 until it is available")


@app.exception_handler(OperationalError)
def db_unavailable(_request, exc: OperationalError):
    log.error("Database connection error: %s", exc.orig)
    return JSONResponse(status_code=503, content={"detail": "Database unavailable"})


@app.get("/health")
def health():
    """Liveness: the API process is up (does not touch the DB)."""
    return {"status": "ok"}


@app.get("/health/db")
def health_db(db: Session = Depends(get_db)):
    """Can the backend reach PostgreSQL?"""
    try:
        db.execute(text("SELECT 1"))
    except SQLAlchemyError:
        raise HTTPException(status_code=503, detail="Database unavailable")
    return {"status": "ok", "database": "reachable"}


@app.get("/version")
def version():
    return {"version": APP_VERSION}


@app.get("/tasks", response_model=list[TaskOut])
def list_tasks(db: Session = Depends(get_db)):
    return db.query(Task).order_by(Task.id).all()


@app.post("/tasks", response_model=TaskOut, status_code=201)
def create_task(body: TaskCreate, db: Session = Depends(get_db)):
    task = Task(title=body.title.strip())
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, db: Session = Depends(get_db)):
    task = db.get(Task, task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    db.delete(task)
    db.commit()
