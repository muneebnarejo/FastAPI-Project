import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.openapi.utils import get_openapi
from fastapi.responses import JSONResponse, Response
from pydantic import BaseModel, ConfigDict, field_validator

DATABASE_PATH = Path(__file__).with_name("tasks.db")
SEED_TASKS = (
    "Learn FastAPI",
    "Build a CRUD API",
    "Publish to GitHub",
)

app = FastAPI(
    title="Task API",
    version="1.0",
)


class Task(BaseModel):
    id: int
    title: str
    done: bool


class ErrorResponse(BaseModel):
    error: str


class TaskCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("title must not be empty")
        return value


class TaskUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str | None = None
    done: bool | None = None

    @field_validator("title")
    @classmethod
    def validate_title(cls, value: str | None) -> str | None:
        if value is None:
            return value
        value = value.strip()
        if not value:
            raise ValueError("title must not be empty")
        return value


@contextmanager
def database_connection() -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialize_database() -> None:
    with database_connection() as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY,
                title TEXT NOT NULL,
                done BOOLEAN NOT NULL DEFAULT 0
            )
            """
        )
        task_count = connection.execute(
            "SELECT COUNT(*) FROM tasks"
        ).fetchone()[0]
        if task_count == 0:
            connection.executemany(
                "INSERT INTO tasks (title, done) VALUES (?, ?)",
                ((title, False) for title in SEED_TASKS),
            )


def task_from_row(row: sqlite3.Row) -> Task:
    return Task(id=row["id"], title=row["title"], done=bool(row["done"]))


initialize_database()


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid request body"},
    )


@app.get(
    "/",
    summary="Describe the API",
    description="Returns the API name, version, and available endpoint prefix.",
)
def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get(
    "/health",
    summary="Check server health",
    description="Returns OK when the API server is running.",
)
def health():
    return {"status": "ok"}


@app.get(
    "/tasks",
    response_model=list[Task],
    summary="List all tasks",
    description="Returns every task stored in the SQLite database.",
)
def list_tasks():
    with database_connection() as connection:
        rows = connection.execute(
            "SELECT id, title, done FROM tasks ORDER BY id"
        ).fetchall()
    return [task_from_row(row) for row in rows]


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Get one task",
    description="Returns a task by numeric ID, or a 404 JSON error when not found.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid task ID."},
        404: {"model": ErrorResponse, "description": "Task was not found."},
    },
)
def get_task(task_id: int):
    with database_connection() as connection:
        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
    if row is not None:
        return task_from_row(row)
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )


@app.post(
    "/tasks",
    response_model=Task,
    status_code=201,
    summary="Create a task",
    description="Creates a task with a trimmed, non-empty title and done=false.",
    responses={400: {"model": ErrorResponse, "description": "Invalid task body."}},
)
def create_task(payload: TaskCreate):
    with database_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO tasks (title, done) VALUES (?, ?)",
            (payload.title, False),
        )
        task_id = cursor.lastrowid
    return Task(id=task_id, title=payload.title, done=False)


@app.put(
    "/tasks/{task_id}",
    response_model=Task,
    summary="Update a task",
    description="Updates the title and/or done flag for an existing task.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid or empty update body."},
        404: {"model": ErrorResponse, "description": "Task was not found."},
    },
)
def update_task(task_id: int, payload: TaskUpdate):
    if payload.title is None and payload.done is None:
        return JSONResponse(
            status_code=400,
            content={"error": "At least one of title or done is required"},
        )

    with database_connection() as connection:
        row = connection.execute(
            "SELECT id, title, done FROM tasks WHERE id = ?",
            (task_id,),
        ).fetchone()
        if row is None:
            return JSONResponse(
                status_code=404,
                content={"error": f"Task {task_id} not found"},
            )

        title = payload.title if payload.title is not None else row["title"]
        done = payload.done if payload.done is not None else bool(row["done"])
        connection.execute(
            "UPDATE tasks SET title = ?, done = ? WHERE id = ?",
            (title, done, task_id),
        )

    return Task(id=task_id, title=title, done=done)


@app.delete(
    "/tasks/{task_id}",
    status_code=204,
    summary="Delete a task",
    description="Deletes an existing task and returns an empty 204 response.",
    responses={
        400: {"model": ErrorResponse, "description": "Invalid task ID."},
        404: {"model": ErrorResponse, "description": "Task was not found."},
    },
)
def delete_task(task_id: int):
    with database_connection() as connection:
        cursor = connection.execute(
            "DELETE FROM tasks WHERE id = ?",
            (task_id,),
        )
    if cursor.rowcount:
        return Response(status_code=204)

    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )


def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema

    schema = get_openapi(title=app.title, version=app.version, routes=app.routes)
    for path in schema["paths"].values():
        for operation in path.values():
            if isinstance(operation, dict):
                operation["responses"].pop("422", None)

    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi
