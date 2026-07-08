# Task Manager API

A small REST API for managing projects and the tasks that belong to them, built with
FastAPI and SQLite. Demonstrates a one-to-many relationship (a project has many tasks)
with a foreign key, plus a summary endpoint that joins the two tables.

## Tech

- **FastAPI** — web framework / routing
- **SQLite** — file-based database (data persists to `taskmanager.db`)
- **Pydantic** — request body validation

## Setup

```bash
pip install -r requirements.txt
uvicorn main:app --reload
```

Then open the interactive API docs at http://127.0.0.1:8000/docs

## Data model

Two related tables — a task belongs to a project via `project_id` (foreign key):

- **projects**: `id`, `name`
- **tasks**: `id`, `title`, `status`, `project_id` → references `projects.id`

## Endpoints

| Method | Path                          | Description                          |
|--------|-------------------------------|--------------------------------------|
| POST   | `/projects`                   | Create a project                     |
| GET    | `/projects`                   | List all projects                    |
| POST   | `/projects/{project_id}/tasks`| Create a task under a project        |
| GET    | `/projects/{project_id}/tasks`| List tasks for one project           |
| GET    | `/summary`                    | Task count per project (JOIN + GROUP BY) |

### Example: summary response

`GET /summary`

```json
[
  {"name": "Website Redesign", "task_count": 3},
  {"name": "Q3 Planning", "task_count": 0}
]
```
