# Task API

A FastAPI CRUD API for managing tasks stored in SQLite. SQLite keeps the data in a single local file, requires no separate database server or setup, and preserves tasks when the API restarts.

## Run locally

Windows PowerShell:

```powershell
cd FastAPI-Project
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

The command above starts the API. On its first start, the app automatically creates `tasks.db` beside `main.py`, creates the `tasks` table, and inserts the three example tasks if the table is empty. The database file is git-ignored, so each clone creates its own database.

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

All CRUD operations use parameterized SQL queries. Restarting the server preserves created and updated tasks and does not restore deleted tasks.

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

## SQLite database screenshot

The screenshot below shows the `tasks` table and its three initial rows in DB Browser for SQLite.

![DB Browser for SQLite showing the tasks table](database-screenshot.png)

## Explore the database (Stage 4)

In DB Browser for SQLite, open `tasks.db` and run this query in the Execute SQL tab:

```sql
SELECT * FROM tasks WHERE done = 0;
```

On a fresh database, it returns the three seeded tasks because each starts with `done = 0`.
