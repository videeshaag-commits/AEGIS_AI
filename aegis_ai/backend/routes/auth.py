from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter()

class SignupRequest(BaseModel):
    name: str
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

@router.post("/signup")
def signup(user: SignupRequest):
    return {
        "status": "success",
        "message": "User registered successfully",
        "user": user
    }

@router.post("/login")
def login(user: LoginRequest):
    return {
        "status": "success",
        "message": "Login successful"
    }