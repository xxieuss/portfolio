import logging
import secrets
from datetime import UTC, datetime, timedelta
from hashlib import sha256
from ipaddress import ip_network
from typing import Annotated

from fastapi import APIRouter, Cookie, Depends, HTTPException, Request, Response
from pwdlib import PasswordHash
from pydantic import BaseModel, Field
from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session

from app.db import DbSession
from app.models import LoginAttempt, LoginSession, User

COOKIE = "__Host-session"
COOKIE_FLAGS = {"secure": True, "httponly": True, "samesite": "strict"}
SESSION_LIFETIME = timedelta(days=30)
ATTEMPTS = 5
ATTEMPTS_WINDOW = timedelta(minutes=15)
MIN_PASSWORD = 12

logger = logging.getLogger(__name__)
passwords = PasswordHash.recommended()
router = APIRouter(prefix="/api/admin")

SessionToken = Annotated[str | None, Cookie(alias=COOKIE, include_in_schema=False)]


class Credentials(BaseModel):
    email: str
    password: str


class Account(BaseModel):
    email: str


class PasswordChange(BaseModel):
    current: str
    new: str = Field(min_length=MIN_PASSWORD)


def digest(token: str) -> str:
    return sha256(token.encode()).hexdigest()


def require_admin(session: DbSession, token: SessionToken = None) -> User:
    user = token and session.scalar(
        select(User)
        .join(LoginSession)
        .where(LoginSession.token_hash == digest(token))
        .where(LoginSession.expires_at > datetime.now(UTC))
    )
    if not user:
        raise HTTPException(status_code=401, detail="Log in first")
    return user


def visitor(request: Request) -> str:
    address = request.client.host
    return str(ip_network(f"{address}/64", strict=False)) if ":" in address else address


def limit_attempts(session: Session, ip: str) -> None:
    session.execute(
        delete(LoginAttempt).where(LoginAttempt.created_at < datetime.now(UTC) - ATTEMPTS_WINDOW)
    )
    session.add(LoginAttempt(ip=ip))
    session.commit()
    attempts = session.scalar(select(func.count()).where(LoginAttempt.ip == ip))
    if attempts > ATTEMPTS:
        raise HTTPException(status_code=429, detail="Too many attempts, try again in 15 minutes")


@router.post("/login", status_code=204)
def log_in(
    credentials: Credentials, request: Request, response: Response, session: DbSession
) -> None:
    ip = visitor(request)
    limit_attempts(session, ip)

    user = session.scalar(select(User))
    if (
        user is None
        or not passwords.verify(credentials.password, user.password_hash)
        or credentials.email.strip().lower() != user.email
    ):
        logger.warning("Failed login from %s", ip)
        raise HTTPException(status_code=401, detail="Wrong email or password")

    now = datetime.now(UTC)
    token = secrets.token_urlsafe(32)
    session.execute(delete(LoginAttempt).where(LoginAttempt.ip == ip))
    session.execute(delete(LoginSession).where(LoginSession.expires_at < now))
    session.add(
        LoginSession(token_hash=digest(token), user_id=user.id, expires_at=now + SESSION_LIFETIME)
    )
    session.commit()
    response.set_cookie(
        COOKIE, token, max_age=int(SESSION_LIFETIME.total_seconds()), **COOKIE_FLAGS
    )


@router.post("/logout", status_code=204)
def log_out(response: Response, session: DbSession, token: SessionToken = None) -> None:
    if token:
        session.execute(delete(LoginSession).where(LoginSession.token_hash == digest(token)))
        session.commit()
    response.delete_cookie(COOKIE, **COOKIE_FLAGS)


@router.get("/me")
def get_account(user: Annotated[User, Depends(require_admin)]) -> Account:
    return Account(email=user.email)


@router.put("/password", status_code=204)
def change_password(
    change: PasswordChange,
    user: Annotated[User, Depends(require_admin)],
    request: Request,
    session: DbSession,
    token: SessionToken = None,
) -> None:
    ip = visitor(request)
    limit_attempts(session, ip)
    if not passwords.verify(change.current, user.password_hash):
        raise HTTPException(status_code=403, detail="The current password is wrong")

    user.password_hash = passwords.hash(change.new)
    session.execute(delete(LoginAttempt).where(LoginAttempt.ip == ip))
    session.execute(delete(LoginSession).where(LoginSession.token_hash != digest(token)))
    session.commit()
