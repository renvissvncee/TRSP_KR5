from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Response

from app.dependencies import require_admin, get_storage

router = APIRouter(
    prefix="/admin",
    tags=["admin"]
)


@router.get("/stats")
def get_stats(
    admin=Depends(require_admin),
    storage=Depends(get_storage)
):
    statuses = [
        task["status"]
        for task in storage["tasks"]
    ]

    return {
        "total_tasks": len(storage["tasks"]),
        "by_status": dict(Counter(statuses))
    }


@router.delete("/tasks/{task_id}", status_code=204)
def admin_delete_task(
    task_id: int,
    admin=Depends(require_admin),
    storage=Depends(get_storage)
):
    for task in storage["tasks"]:
        if task["id"] == task_id:
            storage["tasks"].remove(task)
            return Response(status_code=204)

    raise HTTPException(status_code=404)