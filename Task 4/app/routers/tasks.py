from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import get_current_user, get_storage
from app.schemas import TaskCreate, Task, StatusUpdate

router = APIRouter(
    prefix="/tasks",
    tags=["tasks"]
)


@router.post("", response_model=Task, status_code=201)
def create_task(
    task_data: TaskCreate,
    current_user=Depends(get_current_user),
    storage=Depends(get_storage)
):
    task = {
        "id": storage["next_id"],
        "title": task_data.title,
        "description": task_data.description,
        "status": task_data.status,
        "priority": task_data.priority,
        "owner_id": current_user["id"]
    }

    storage["tasks"].append(task)
    storage["next_id"] += 1

    return task


@router.get("", response_model=list[Task])
def get_tasks(
    current_user=Depends(get_current_user),
    storage=Depends(get_storage)
):
    return [
        task for task in storage["tasks"]
        if task["owner_id"] == current_user["id"]
    ]


@router.get("/{task_id}", response_model=Task)
def get_task(
    task_id: int,
    current_user=Depends(get_current_user),
    storage=Depends(get_storage)
):
    for task in storage["tasks"]:
        if (
            task["id"] == task_id
            and task["owner_id"] == current_user["id"]
        ):
            return task

    raise HTTPException(status_code=404)


@router.patch("/{task_id}/status", response_model=Task)
def update_status(
    task_id: int,
    status_data: StatusUpdate,
    current_user=Depends(get_current_user),
    storage=Depends(get_storage)
):
    for task in storage["tasks"]:
        if (
            task["id"] == task_id
            and task["owner_id"] == current_user["id"]
        ):
            task["status"] = status_data.status
            return task

    raise HTTPException(status_code=404)


@router.delete("/{task_id}", status_code=204)
def delete_task(
    task_id: int,
    current_user=Depends(get_current_user),
    storage=Depends(get_storage)
):
    for task in storage["tasks"]:
        if (
            task["id"] == task_id
            and task["owner_id"] == current_user["id"]
        ):
            storage["tasks"].remove(task)
            return Response(status_code=204)

    raise HTTPException(status_code=404)