from fastapi import FastAPI , HTTPException
from pydantic import BaseModel
import sqlite3
import bcrypt

app=FastAPI()

class Project(BaseModel):
    name:str

class TASK(BaseModel):
    title: str
    status: bool= False

class User(BaseModel):
    username: str
    password: str

def get_db():
    conn=sqlite3.connect("taskmanager.db")
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db()
conn.execute(
    "CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT)"
)
conn.execute(
    "CREATE TABLE IF NOT EXISTS tasks(id INTEGER PRIMARY KEY, title TEXT NOT NULL, status BOOLEAN NOT NULL DEFAULT 0, project_id INTEGER, CONSTRAINT fk_project FOREIGN KEY (project_id) REFERENCES projects(id))"
)
conn.execute(
    "CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, username TEXT UNIQUE NOT NULL, password_hash TEXT NOT NULL)"
)
conn.commit()
conn.close()

@app.get("/")
def home():
    return {"app": "task manager"}

@app.post("/projects")
def create_project(project:Project):
    conn=get_db()
    conn.execute(
        "INSERT INTO projects(name) VALUES(?)",
        (project.name,),
    )
    conn.commit()
    conn.close()
    return{
        "Saved Successfully": {"name":project.name}
    }

@app.get("/projects")
def list_projects():
    conn = get_db()
    rows = conn.execute(
        "SELECT id, name from projects"
    ).fetchall()
    conn.close()
    return[dict(row) for row in rows]

@app.post("/projects/{project_id}/tasks")
def create_task(project_id:int, task:TASK):
    conn=get_db()
    conn.execute(
        "INSERT INTO tasks(title, status, project_id) VALUES(?,?,?)",
        (task.title,task.status,project_id),
    )
    conn.commit()
    conn.close()
    return{
        "Task saved successfully":{"title":task.title}
    }
@app.get("/projects/{project_id}/tasks")
def list_tasks(project_id: int):
    conn=get_db()
    rows = conn.execute(
        "SELECT id, title, status, project_id FROM tasks WHERE project_id = ?",(project_id,),
    ).fetchall()
    conn.close()
    return[dict(row) for row in rows]

@app.get("/summary")
def summary():
    conn =get_db()
    rows = conn.execute(
        """
        SELECT projects.name, COUNT(tasks.id) AS task_count 
        FROM projects 
        LEFT JOIN tasks on tasks.project_id = projects.id GROUP by projects.id
        """
    ).fetchall()
    conn.close()
    return[dict(row) for row in rows]

@app.post("/register")
def register(user:User):
    password_hash = bcrypt.hashpw(user.password.encode(),bcrypt.gensalt())
    conn = get_db()
    try:
        conn.execute(
            "INSERT INTO users(username,password_hash)VALUES(?,?)",
            (user.username, password_hash),
        )
        conn.commit()
    except sqlite3.IntegrityError:
        conn.close()
        raise HTTPException(status_code = 400, detail = "Username already taken")
    conn.close()
    return {"registered": user.username}   
