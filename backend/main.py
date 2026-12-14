import os
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.auth import USERS, login_user, resolve_identity
from agents.graph import run_research
from memory.database import (
    initialize_db,
    save_research,
    get_history
)

app = FastAPI(
    title="ResearchFlow AI API",
    description="Multi-Agent Research System with Signed-Token RBAC",
    version="1.0.0"
)

cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", "*").split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins or ["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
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
    authorization: str = Header(default=""),
):
    username, _ = resolve_identity(
        ["admin", "analyst", "viewer"],
        authorization=authorization,
    )

    clean_topic = data.topic.strip()
    if not clean_topic:
        raise HTTPException(status_code=400, detail="Topic is required")

    try:
        result = run_research(clean_topic)
        save_research(
            username,
            clean_topic,
            result["report"]
        )
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Research workflow error: {exc}"
        ) from exc

    return {
        "topic": clean_topic,
        "plan": result["plan"],
        "steps": result["steps"],
        "sources": result["sources"],
        "analysis": result["analysis"],
        "findings": result.get("findings", result["analysis"]),
        "report": result["report"]
    }


@app.get("/history")
def history(
    authorization: str = Header(default=""),
):
    username, _ = resolve_identity(
        ["admin", "analyst", "viewer"],
        authorization=authorization,
    )

    try:
        records = get_history(username)
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Database read error: {exc}"
        ) from exc

    return {"history": records}


@app.get("/admin/users")
def admin_users(
    authorization: str = Header(default=""),
):
    resolve_identity(
        ["admin"],
        authorization=authorization,
    )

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
