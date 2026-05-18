from fastapi import Header, HTTPException, Depends

from app.storage import storage


def get_current_user(
    x_user_id: str | None = Header(None),
    x_user_role: str = Header("user")
):
    if x_user_id is None:
        raise HTTPException(status_code=401, detail="Missing X-User-Id")

    try:
        user_id = int(x_user_id)
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid X-User-Id")

    return {
        "id": user_id,
        "role": x_user_role
    }


def require_admin(
    current_user=Depends(get_current_user)
):
    if current_user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    return current_user


def get_storage():
    return storage