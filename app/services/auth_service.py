"""Authentication service: registration, login and JWT issuance.

Encapsulates all authentication business rules so the routers remain thin:

* Registration hashes the password with bcrypt, enforces email uniqueness, and
  creates the borrower's 1:1 financial profile up front (so income/expenses
  proxies resolve immediately).
* Login verifies credentials and mints a signed JWT access token.
"""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.core.exceptions import AlreadyExistsError, AuthenticationError
from app.core.logging import get_logger
from app.core.security import create_access_token, hash_password, verify_password
from app.models.financial_profile import FinancialProfile
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.auth import LoginIn, RegisterIn

logger = get_logger(__name__)


def register_user(db: Session, data: RegisterIn) -> User:
    """Register a new borrower and create an empty financial profile.

    Args:
        db: Active database session.
        data: Validated registration payload.

    Returns:
        The newly created :class:`User`.

    Raises:
        AlreadyExistsError: If the email is already registered.
    """
    repo = UserRepository(db)

    if repo.get_by_email(data.email) is not None:
        raise AlreadyExistsError("An account with this email already exists.")

    user = User(
        name=data.name,
        email=data.email,
        password=hash_password(data.password),
    )
    # Create the 1:1 profile alongside the user so the income/expenses hybrid
    # properties resolve to concrete values (0.0) instead of a missing relation.
    user.profile = FinancialProfile(
        monthly_income=0.0,
        monthly_expenses=0.0,
        existing_debts=0.0,
        lump_sum_available=0.0,
        financial_health_score=0.0,
    )

    created = repo.add(user)
    logger.info("Registered new user user_id=%s", created.user_id)
    return created


def authenticate(db: Session, data: LoginIn) -> str:
    """Verify credentials and return a signed JWT access token.

    Args:
        db: Active database session.
        data: Validated login payload.

    Returns:
        A signed JWT whose subject is the authenticated user's id.

    Raises:
        AuthenticationError: If the email is unknown or the password is wrong.
    """
    repo = UserRepository(db)
    user = repo.get_by_email(data.email)

    if user is None or not verify_password(data.password, user.password):
        # Identical error for both cases to avoid leaking which emails exist.
        raise AuthenticationError("Incorrect email or password.")

    token = create_access_token(subject=user.user_id)
    logger.info("Issued access token for user_id=%s", user.user_id)
    return token
