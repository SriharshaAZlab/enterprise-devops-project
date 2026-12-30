from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional

app = FastAPI(
    title="Enterprise Task Management API",
    description="An internal task management application",
    version="1.0.0"
)

# Request model
class TaskCreate(BaseModel):
    title: str
    description: Optional[str] = None
    status: str = "pending"


# In-memory task storage
tasks = {}
task_id_counter = 1


@app.get("/")
def home():
    return {
        "message": "Enterprise Task Management API",
        "version": "1.0.0"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.post("/tasks", status_code=201)
def create_task(task: TaskCreate):
    global task_id_counter

    task_data = {
        "id": task_id_counter,
        "title": task.title,
        "description": task.description,
        "status": task.status
    }

    tasks[task_id_counter] = task_data
    task_id_counter += 1

    return task_data


@app.get("/tasks")
def get_all_tasks():
    return list(tasks.values())


@app.get("/tasks/{task_id}")
def get_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    return tasks[task_id]


@app.put("/tasks/{task_id}")
def update_task(task_id: int, task: TaskCreate):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    tasks[task_id].update(task.model_dump())

    return tasks[task_id]


@app.delete("/tasks/{task_id}")
def delete_task(task_id: int):
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")

    del tasks[task_id]

    return {
        "message": "Task deleted successfully"
    }
