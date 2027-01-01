import re
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.auth import COOKIE
from app.create_admin import create_admin
from app.main import app
from app.models import LoginAttempt, LoginSession, User

EMAIL = "anna@example.com"
PASSWORD = "correct horse battery"


@pytest.fixture(autouse=True)
def account(session: Session) -> None:
    create_admin(session, EMAIL, PASSWORD)


def log_in(client: TestClient, email: str = EMAIL, password: str = PASSWORD) -> Response:
    return client.post("/api/admin/login", json={"email": email, "password": password})


def status(client: TestClient) -> int:
    return client.get("/api/admin/me").status_code


def test_login_lets_in(client: TestClient) -> None:
    assert status(client) == 401
    assert log_in(client).status_code == 204
    assert client.get("/api/admin/me").json() == {"email": EMAIL}


def test_everything_else_is_closed(client: TestClient) -> None:
    for path, methods in app.openapi()["paths"].items():
        if not path.startswith("/api/admin/") or path.endswith(("/login", "/logout")):
            continue
        for method in methods:
            answer = client.request(method, re.sub(r"{\w+}", "1", path))
            assert answer.status_code == 401, f"{method} {path}"


def test_cookie_is_protected(client: TestClient) -> None:
    cookie = log_in(client).headers["set-cookie"]

    assert cookie.startswith("__Host-session=")
    for flag in ("HttpOnly", "Secure", "SameSite=strict", "Path=/"):
        assert flag in cookie


@pytest.mark.parametrize(
    ("email", "password"), [(EMAIL, "wrong password"), ("other@example.com", PASSWORD)]
)
def test_wrong_login_stays_outside(client: TestClient, email: str, password: str) -> None:
    response = log_in(client, email, password)

    assert response.status_code == 401
    assert "set-cookie" not in response.headers


def test_sixth_attempt_is_refused(client: TestClient, session: Session) -> None:
    for _ in range(5):
        assert log_in(client, password="wrong password").status_code == 401
    assert log_in(client).status_code == 429

    neighbour = TestClient(app, base_url="https://testserver", client=("203.0.113.7", 50000))
    assert log_in(neighbour).status_code == 204

    session.execute(
        update(LoginAttempt).values(created_at=datetime.now(UTC) - timedelta(minutes=16))
    )
    assert log_in(client).status_code == 204


def test_ipv6_network_is_one_visitor(client: TestClient) -> None:
    codes = [
        log_in(TestClient(app, client=(f"2001:db8::{number}", 50000)), password="wrong").status_code
        for number in range(6)
    ]

    assert codes == [401] * 5 + [429]


def test_logout_ends_the_session(client: TestClient) -> None:
    log_in(client)
    token = client.cookies[COOKIE]

    assert client.post("/api/admin/logout").status_code == 204
    client.cookies.set(COOKIE, token)
    assert status(client) == 401


def test_session_expires(client: TestClient, session: Session) -> None:
    log_in(client)
    session.execute(update(LoginSession).values(expires_at=datetime.now(UTC)))

    assert status(client) == 401


def test_new_password_logs_out_everywhere(client: TestClient, session: Session) -> None:
    log_in(client)
    create_admin(session, EMAIL, "another long password")

    assert status(client) == 401
    assert log_in(client).status_code == 401


def test_database_keeps_only_hashes(client: TestClient, session: Session) -> None:
    log_in(client)

    assert session.scalar(select(User.password_hash)).startswith("$argon2id$")
    assert session.scalar(select(LoginSession.token_hash)) != client.cookies[COOKIE]


def change_password(client: TestClient, current: str, new: str) -> int:
    answer = client.put("/api/admin/password", json={"current": current, "new": new})
    return answer.status_code


def test_changed_password_logs_out_other_devices(client: TestClient) -> None:
    phone = TestClient(app, base_url="https://testserver")
    log_in(phone)
    log_in(client)

    assert change_password(client, PASSWORD, "new long password") == 204
    assert (status(client), status(phone)) == (200, 401)
    assert log_in(phone).status_code == 401
    assert log_in(phone, password="new long password").status_code == 204


def test_password_change_needs_the_current_one(client: TestClient) -> None:
    log_in(client)

    assert change_password(client, PASSWORD, "too short") == 422
    codes = [change_password(client, "wrong password", "new long password") for _ in range(6)]
    assert codes == [403] * 5 + [429]
