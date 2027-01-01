from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import Engine, create_engine, text
from sqlalchemy.orm import Session

from app import db
from app.auth import require_admin
from app.main import app
from app.models import Base


@pytest.fixture(scope="session")
def engine() -> Iterator[Engine]:
    with db.engine.connect().execution_options(isolation_level="AUTOCOMMIT") as connection:
        connection.execute(text("DROP DATABASE IF EXISTS portfolio_test WITH (FORCE)"))
        connection.execute(text("CREATE DATABASE portfolio_test"))
    engine = create_engine(db.engine.url.set(database="portfolio_test"))
    Base.metadata.create_all(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine: Engine) -> Iterator[Session]:
    with engine.connect() as connection:
        transaction = connection.begin()
        with Session(connection, join_transaction_mode="create_savepoint") as session:
            yield session
        transaction.rollback()


@pytest.fixture
def client(session: Session) -> Iterator[TestClient]:
    def get_session() -> Iterator[Session]:
        try:
            yield session
        finally:
            session.rollback()

    app.dependency_overrides[db.get_session] = get_session
    yield TestClient(app, base_url="https://testserver")
    app.dependency_overrides.clear()


@pytest.fixture
def admin(client: TestClient) -> TestClient:
    app.dependency_overrides[require_admin] = lambda: None
    return client
