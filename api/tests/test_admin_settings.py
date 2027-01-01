from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.seed import seed

SETTINGS = "/api/admin/settings"


@pytest.fixture(autouse=True)
def content(session: Session) -> None:
    seed(session)


def test_saving_the_same_changes_nothing(admin: TestClient) -> None:
    before = admin.get("/api/settings").json()

    assert admin.put(SETTINGS, json=admin.get(SETTINGS).json()).status_code == 200
    assert admin.get("/api/settings").json() == before


def test_translation_appears_on_the_site(admin: TestClient) -> None:
    settings = admin.get(SETTINGS).json()
    settings["profile"]["name"]["uk"] = "Анна Кондрюк"
    admin.put(SETTINGS, json=settings)

    names = [
        admin.get(f"/api/settings?lang={language}").json()["profile"]["name"]
        for language in ("en", "uk", "fr")
    ]
    assert names == ["Anna Kondriuk", "Анна Кондрюк", "Anna Kondriuk"]


@pytest.mark.parametrize(
    ("section", "key", "value"),
    [
        ("profile", "name", {"uk": "Анна"}),
        ("skills", 0, {"icon": "server"}),
        ("links", 0, {"title": {"en": "Email"}, "url": "javascript:alert(1)"}),
    ],
)
def test_wrong_settings_are_not_saved(
    admin: TestClient, section: str, key: str | int, value: Any
) -> None:
    before = admin.get(SETTINGS).json()
    settings = admin.get(SETTINGS).json()
    settings[section][key] = value

    assert admin.put(SETTINGS, json=settings).status_code == 422
    assert admin.put(SETTINGS, json={"links": []}).status_code == 422
    assert admin.get(SETTINGS).json() == before
