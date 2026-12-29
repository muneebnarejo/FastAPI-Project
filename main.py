from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pydantic import BaseModel

app = FastAPI(
    title="Task API",
    version="1.0",
)


class Task(BaseModel):
    id: int
    title: str
    done: bool


tasks: list[Task] = [
    Task(id=1, title="Learn FastAPI", done=False),
    Task(id=2, title="Build a CRUD API", done=False),
    Task(id=3, title="Publish to GitHub", done=False),
]


@app.get("/", summary="Hello, server")
def root():
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health", summary="Check server health")
def health():
    return {"status": "ok"}


@app.get("/tasks", response_model=list[Task], summary="List all tasks")
def list_tasks():
    return tasks


@app.get("/tasks/{task_id}", response_model=Task, summary="Get one task")
def get_task(task_id: int):
    for task in tasks:
        if task.id == task_id:
            return task
    return JSONResponse(
        status_code=404,
        content={"error": f"Task {task_id} not found"},
    )
