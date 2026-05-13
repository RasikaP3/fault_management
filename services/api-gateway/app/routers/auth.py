from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

router = APIRouter()

# =========================
# ✅ STATIC USERS
# =========================

STATIC_USERS = [
    {
        "id": "1",
        "name": "NOC Engineer",
        "email": "engineer@noc.com",
        "password": "engineer123",
        "role": "noc_engineer"
    },
    {
        "id": "2",
        "name": "NOC Supervisor",
        "email": "supervisor@noc.com",
        "password": "supervisor123",
        "role": "noc_supervisor"
    }
]


# =========================
# REQUEST MODELS
# =========================

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


# =========================
# LOGIN
# =========================

@router.post("/login")
def login(payload: LoginRequest):
    user = next(
        (u for u in STATIC_USERS if u["email"] == payload.email),
        None
    )

    if not user or user["password"] != payload.password:
        raise HTTPException(status_code=401, detail="Invalid email or password")

    return {
        "message": "Login successful",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        },
        "token": f"mock-token-{user['id']}"
    }


# =========================
# FORGOT PASSWORD
# =========================

@router.post("/forgot-password")
def forgot_password(payload: ForgotPasswordRequest):
    user = next(
        (u for u in STATIC_USERS if u["email"] == payload.email),
        None
    )

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    return {
        "message": "Password reset link generated",
        "email": payload.email,
        "reset_token": "mock-reset-token"
    }


# =========================
# GET USERS
# =========================

@router.get("/users")
def get_users():
    users = []

    for user in STATIC_USERS:
        users.append({
            "id": user["id"],
            "name": user["name"],
            "email": user["email"],
            "role": user["role"]
        })

    return users