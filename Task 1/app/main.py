import os
from enum import Enum
from typing import Optional

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI()

tasks = []
next_id = 1


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskCreate(BaseModel):
    title: str = Field(min_length=3, max_length=80)
    description: Optional[str] = None
    status: TaskStatus
    priority: int = Field(ge=1, le=5)


class Task(TaskCreate):
    id: int
    owner_id: int


class StatusUpdate(BaseModel):
    status: TaskStatus


def get_current_user_id(x_user_id: str | None = Header(None)):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Missing X-User-Id")

    try:
        return int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id")


@app.get("/health")
def health():
    return {
        "status": "ok",
        "env": os.getenv("APP_ENV", "local")
    }


@app.post("/tasks", response_model=Task, status_code=201)
def create_task(task_data: TaskCreate, x_user_id: str | None = Header(None)):
    global next_id

    user_id = get_current_user_id(x_user_id)

    task = {
        "id": next_id,
        "title": task_data.title,
        "description": task_data.description,
        "status": task_data.status,
        "priority": task_data.priority,
        "owner_id": user_id
    }

    tasks.append(task)
    next_id += 1

    return task


@app.get("/tasks", response_model=list[Task])
def get_tasks(
    status: Optional[TaskStatus] = None,
    min_priority: Optional[int] = None,
    x_user_id: str | None = Header(None)
):
    user_id = get_current_user_id(x_user_id)

    result = [task for task in tasks if task["owner_id"] == user_id]

    if status:
        result = [task for task in result if task["status"] == status]

    if min_priority:
        result = [
            task for task in result
            if task["priority"] >= min_priority
        ]

    return result


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int, x_user_id: str | None = Header(None)):
    user_id = get_current_user_id(x_user_id)

    for task in tasks:
        if task["id"] == task_id and task["owner_id"] == user_id:
            return task

    raise HTTPException(status_code=404, detail="Task not found")


@app.patch("/tasks/{task_id}/status", response_model=Task)
def update_status(
    task_id: int,
    status_data: StatusUpdate,
    x_user_id: str | None = Header(None)
):
    user_id = get_current_user_id(x_user_id)

    for task in tasks:
        if task["id"] == task_id and task["owner_id"] == user_id:
            task["status"] = status_data.status
            return task

    raise HTTPException(status_code=404, detail="Task not found")


@app.delete("/tasks/{task_id}", status_code=204)
def delete_task(task_id: int, x_user_id: str | None = Header(None)):
    user_id = get_current_user_id(x_user_id)

    for task in tasks:
        if task["id"] == task_id and task["owner_id"] == user_id:
            tasks.remove(task)
            return Response(status_code=204)

    raise HTTPException(status_code=404, detail="Task not found")