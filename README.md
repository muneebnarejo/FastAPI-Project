# Task API

A FastAPI CRUD API for managing an in-memory to-do list. Tasks are stored only while the server process is running.

## Run locally

Windows PowerShell:

```powershell
cd FastAPI-Project
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open:

- API: http://localhost:8000/
- Swagger UI: http://localhost:8000/docs
- Health check: http://localhost:8000/health

Run the tests:

```powershell
python -m pytest -q
```

## Endpoints

| Method | Path | Success status | Description |
|---|---|---:|---|
| GET | `/` | 200 | API name, version, and endpoint prefix |
| GET | `/health` | 200 | Server health |
| GET | `/tasks` | 200 | List all tasks |
| GET | `/tasks/{id}` | 200 / 404 | Get one task |
| POST | `/tasks` | 201 / 400 | Create a task from `{"title":"Buy milk"}` |
| PUT | `/tasks/{id}` | 200 / 400 / 404 | Replace a task's title and/or done flag |
| DELETE | `/tasks/{id}` | 204 / 404 | Delete a task |

Create a task:

```json
{"title": "Buy milk"}
```

Update a task:

```json
{"title": "Buy oat milk", "done": true}
```

## Example curl output

```text
HTTP/1.1 404 Not Found
date: Tue, 29 Dec 2026 18:32:35 GMT
server: uvicorn
content-length: 29
content-type: application/json

{"error":"Task 99 not found"}
```

## Swagger UI

![Swagger UI showing all Task API endpoints](swagger-ui.png)

## Explore the database (Stage 4)

Open `tasks.db` in DB Browser for SQLite and run this query in the Execute SQL tab:

```sql
SELECT * FROM tasks WHERE done = 0;
```

On a fresh database, it returns the three seeded tasks because each starts with `done = 0`.
