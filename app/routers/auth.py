"""Authentication endpoints: register, login and a debug identity check."""
from __future__ import annotations

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.auth.dependencies import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.auth import LoginIn, RegisterIn, Token, UserOut
from app.services import auth_service

router = APIRouter(tags=["auth"])


@router.post("/register", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def register(data: RegisterIn, db: Session = Depends(get_db)) -> User:
    """Register a new borrower account and create its financial profile."""
    return auth_service.register_user(db, data)


@router.post("/login", response_model=Token)
def login(data: LoginIn, db: Session = Depends(get_db)) -> Token:
    """Authenticate a borrower and return a JWT access token."""
    access_token = auth_service.authenticate(db, data)
    return Token(access_token=access_token)


@router.get("/debug-user", response_model=UserOut)
def debug_user(current_user: User = Depends(get_current_user)) -> User:
    """Return the currently authenticated borrower (debug/identity check)."""
    return current_user
