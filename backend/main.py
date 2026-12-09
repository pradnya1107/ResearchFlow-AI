
import os
from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

from backend.auth import USERS, login_user, require_role
from agents.graph import run_research
from memory.database import (
    initialize_db,
    save_research,
    get_history
)

app = FastAPI(
    title="ResearchFlow AI API",
    description="Multi-Agent Research System with RBAC",
    version="1.0.0"
)

initialize_db()


class LoginRequest(BaseModel):
    username: str
    password: str


class ResearchRequest(BaseModel):
    topic: str


@app.get("/")
def home():
    return {
        "app": "ResearchFlow AI",
        "status": "online"
    }


@app.post("/login")
def login(data: LoginRequest):
    return login_user(data.username, data.password)


@app.post("/research")
def research(
    data: ResearchRequest,
    x_role: str = Header(default=""),
    x_username: str = Header(default="user")
):
    if x_role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=403, detail="Access denied")

    if not data.topic.strip():
        raise HTTPException(status_code=400, detail="Topic is required")

    result = run_research(data.topic)

    save_research(
        x_username,
        data.topic,
        result["report"]
    )

    return {
        "topic": data.topic,
        "plan": result["plan"],
        "steps": result["steps"],
        "sources": result["sources"],
        "analysis": result["analysis"],
        "report": result["report"]
    }


@app.get("/history")
def history(
    x_username: str = Header(default="user"),
    x_role: str = Header(default="")
):
    if x_role not in ["admin", "analyst", "viewer"]:
        raise HTTPException(status_code=403, detail="Access denied")

    return {"history": get_history(x_username)}


@app.get("/admin/users")
def admin_users(
    x_role: str = Header(default="")
):
    require_role(["admin"], x_role)

    return {
        "message": "Admin access granted",
        "users": [
            {"username": name, "role": data["role"]}
            for name, data in USERS.items()
        ]
    }


@app.get("/health")
def health():
    return {"status": "healthy"}
