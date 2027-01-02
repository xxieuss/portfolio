from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Setting
from app.seed import read, seed


def test_site_gets_the_same_content(client: TestClient, session: Session) -> None:
    assert seed(session)

    projects = client.get("/api/projects").json()
    for project in projects:
        assert project["cover"].pop("srcset") is None
    expected = read("projects.json")
    assert [answer | item for answer, item in zip(projects, expected, strict=True)] == projects

    settings = read("settings.json")
    settings["profile"]["avatar"] = None
    for chapter in settings["profile"]["path"]:
        chapter.setdefault("now", False)
    assert client.get("/api/settings").json() == settings


def test_existing_content_stays(client: TestClient, session: Session) -> None:
    session.add(Setting(key="links", value=[{"title": {"en": "Email"}, "url": None}]))
    session.commit()

    assert not seed(session)
    assert client.get("/api/projects").json() == []
    assert client.get("/api/settings").json()["links"] == [{"title": "Email", "url": None}]
