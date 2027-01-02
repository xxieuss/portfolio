from datetime import UTC, date, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Certificate, Image, Project, Setting, Tag


def published(slug: str, **fields: Any) -> Project:
    return Project(
        slug=slug,
        cover=Image(alt={"en": "Cover"}, width=1600, height=920),
        published_at=datetime.now(UTC),
        **{"title": {"en": slug}} | fields,
    )


def save(session: Session, *rows: Any) -> None:
    session.add_all(rows)
    session.commit()


def test_projects_come_in_order_and_without_drafts(client: TestClient, session: Session) -> None:
    save(
        session,
        published("fourth", position=2),
        published("third", position=1),
        published("second", home_place=2),
        published("first", home_place=1),
        Project(slug="draft", title={"en": "Draft"}),
    )

    projects = client.get("/api/projects").json()

    assert [(project["slug"], project["featured"]) for project in projects] == [
        ("first", True),
        ("second", True),
        ("third", False),
        ("fourth", False),
    ]


def test_project_has_everything_the_site_shows(client: TestClient, session: Session) -> None:
    save(
        session,
        published(
            "pai",
            title={"en": "Pai"},
            summary={"en": "A portfolio tracker"},
            status={"en": "Winner"},
            status_icon="trophy",
            tags=[
                Tag(name={"en": "DevOps"}, icon="server", position=1),
                Tag(name={"en": "Idea"}, icon="idea", position=0),
            ],
            frame="window",
            home_place=1,
            images=[Image(file="page", alt={"en": "Page"}, width=1440, height=900)],
            client={"en": "Acme"},
            year=2026,
            tools="Vue, Figma",
            url="https://example.com",
            is_online=False,
            draft={"title": {"en": "Not published yet"}},
        ),
    )

    assert client.get("/api/projects").json() == [
        {
            "slug": "pai",
            "title": "Pai",
            "summary": "A portfolio tracker",
            "status": {"icon": "trophy", "title": "Winner"},
            "roles": [
                {"icon": "idea", "title": "Idea"},
                {"icon": "server", "title": "DevOps"},
            ],
            "featured": True,
            "frame": "window",
            "cover": {"src": None, "srcset": None, "alt": "Cover", "width": 1600, "height": 920},
            "images": [
                {
                    "src": "/api/media/page-1440.webp",
                    "srcset": "/api/media/page-480.webp 480w, "
                    "/api/media/page-960.webp 960w, /api/media/page-1440.webp 1440w",
                    "alt": "Page",
                    "width": 1440,
                    "height": 900,
                }
            ],
            "client": "Acme",
            "year": 2026,
            "tools": "Vue, Figma",
            "url": "https://example.com",
            "online": False,
        }
    ]


@pytest.mark.parametrize(("lang", "title"), [("en", "Portal"), ("uk", "Портал"), ("fr", "Portal")])
def test_empty_translation_comes_in_english(
    client: TestClient, session: Session, lang: str, title: str
) -> None:
    save(session, published("portal", title={"en": "Portal", "uk": "Портал", "fr": ""}))

    assert client.get("/api/projects", params={"lang": lang}).json()[0]["title"] == title


def test_certificates(client: TestClient, session: Session) -> None:
    save(
        session,
        Certificate(title={"en": "B"}, issuer="SoftServe", issued_on=date(2025, 6, 1), position=1),
        Certificate(title={"en": "A"}, issuer="SoftServe", issued_on=date(2026, 12, 1)),
    )

    assert client.get("/api/certificates").json() == [
        {"title": "A", "issuer": "SoftServe", "year": 2026, "url": None, "image": None},
        {"title": "B", "issuer": "SoftServe", "year": 2025, "url": None, "image": None},
    ]


def test_settings(client: TestClient, session: Session) -> None:
    empty = {
        "profile": {"name": "", "role": "", "tagline": "", "avatar": None, "path": []},
        "skills": [],
        "links": [],
    }
    assert client.get("/api/settings").json() == empty

    save(
        session,
        Setting(
            key="profile",
            value={"name": {"en": "Anna"}, "path": [{"title": {"en": "Now"}, "text": {"en": "…"}}]},
        ),
        Setting(key="links", value=[{"title": {"en": "Email"}, "url": "mailto:hello@kondriuk.me"}]),
        Setting(key="search", value={"title": {"en": "Not for the site"}}),
    )

    assert client.get("/api/settings").json() == {
        "profile": {
            "name": "Anna",
            "role": "",
            "tagline": "",
            "avatar": None,
            "path": [{"title": "Now", "text": "…", "now": False}],
        },
        "skills": [],
        "links": [{"title": "Email", "url": "mailto:hello@kondriuk.me"}],
    }
