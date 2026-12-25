import pytest
from fastapi.testclient import TestClient

from app import main

client = TestClient(main.app)


@pytest.mark.parametrize(("ready", "status_code"), [(True, 200), (False, 503)])
def test_healthz(monkeypatch: pytest.MonkeyPatch, ready: bool, status_code: int) -> None:
    monkeypatch.setattr(main, "database_is_ready", lambda: ready)

    assert client.get("/api/healthz").status_code == status_code
