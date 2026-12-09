
from fastapi import Header, HTTPException

USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "analyst": {"password": "analyst123", "role": "analyst"},
    "viewer": {"password": "viewer123", "role": "viewer"}
}


def login_user(username, password):
    user = USERS.get(username)

    if not user or user["password"] != password:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    return {
        "username": username,
        "role": user["role"],
        "token": f"demo-{user['role']}-{username}"
    }


def require_role(
    allowed_roles,
    x_role: str = Header(default="")
):
    if x_role not in allowed_roles:
        raise HTTPException(
            status_code=403,
            detail="Forbidden: insufficient permissions"
        )

    return x_role
