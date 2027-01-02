from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Image
from app.seed import seed

SETTINGS = "/api/admin/settings"


@pytest.fixture(autouse=True)
def seeded(session: Session) -> None:
    seed(session)


def settings(admin: TestClient) -> dict[str, Any]:
    return admin.get(SETTINGS).json()["content"]


def test_saving_the_same_changes_nothing(admin: TestClient) -> None:
    before = admin.get("/api/settings").json()

    assert admin.put(SETTINGS, json=settings(admin)).status_code == 200
    assert admin.get("/api/settings").json() == before


def test_translation_appears_on_the_site(admin: TestClient) -> None:
    content = settings(admin)
    content["profile"]["name"]["uk"] = "Анна Кондрюк"
    admin.put(SETTINGS, json=content)

    names = [
        admin.get(f"/api/settings?lang={language}").json()["profile"]["name"]
        for language in ("en", "uk", "fr")
    ]
    assert names == ["Anna Kondriuk", "Анна Кондрюк", "Anna Kondriuk"]


def test_avatar_appears_and_leaves(admin: TestClient, session: Session) -> None:
    image = Image(file="me", width=480, height=480)
    session.add(image)
    session.commit()
    content = settings(admin)

    content["profile"]["avatar"] = {"id": image.id, "alt": {}}
    answer = admin.put(SETTINGS, json=content).json()
    assert (answer["content"], answer["avatar"]["id"]) == (content, image.id)
    avatar = admin.get("/api/settings").json()["profile"]["avatar"]
    assert avatar["src"] == "/api/media/me-480.webp"

    content["profile"]["avatar"] = None
    admin.put(SETTINGS, json=content)
    assert admin.get("/api/settings").json()["profile"]["avatar"] is None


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
    before, content = settings(admin), settings(admin)
    content[section][key] = value

    assert admin.put(SETTINGS, json=content).status_code == 422
    assert admin.put(SETTINGS, json={"links": []}).status_code == 422
    assert settings(admin) == before
