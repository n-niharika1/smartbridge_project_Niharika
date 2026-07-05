"""FastAPI security dependencies for resolving the authenticated user."""
from __future__ import annotations

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError
from app.core.security import decode_access_token
from app.database.session import get_db
from app.models.user import User
from app.repositories.user_repo import UserRepository

# tokenUrl points at the login endpoint so Swagger's "Authorize" flow works.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login", auto_error=False)


def get_current_user(
    token: str | None = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Resolve and return the authenticated user from a bearer JWT.

    Raises:
        AuthenticationError: If the token is missing, invalid, or the user is gone.
    """
    if not token:
        raise AuthenticationError("Not authenticated.")

    payload = decode_access_token(token)
    if payload is None:
        raise AuthenticationError("Invalid or expired token.")

    subject = payload.get("sub")
    if subject is None:
        raise AuthenticationError("Invalid token payload.")

    try:
        user_id = int(subject)
    except (TypeError, ValueError):
        raise AuthenticationError("Invalid token subject.")

    user = UserRepository(db).get_by_id(user_id)
    if user is None:
        raise AuthenticationError("User no longer exists.")
    return user
