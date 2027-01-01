from datetime import UTC, datetime
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import Image, Project

PROJECTS = "/api/admin/projects"


def picture(session: Session, alt: str = "Cover") -> dict[str, Any]:
    image = Image(width=1600, height=920)
    session.add(image)
    session.commit()
    return {"id": image.id, "alt": {"en": alt}}


def create(admin: TestClient, **content: Any) -> int:
    project_id = admin.post(PROJECTS).json()["id"]
    save(admin, project_id, **content)
    return project_id


def save(admin: TestClient, project_id: int, **content: Any) -> None:
    assert admin.put(f"{PROJECTS}/{project_id}", json=content).status_code == 200


def publish(admin: TestClient, project_id: int) -> Response:
    return admin.post(f"{PROJECTS}/{project_id}/publish")


def on_site(admin: TestClient) -> list[str]:
    return [project["title"] for project in admin.get("/api/projects").json()]


def test_draft_is_seen_only_in_the_admin_panel(admin: TestClient, session: Session) -> None:
    project_id = create(admin, title={"en": "Landing"}, cover=picture(session))

    project = admin.get(PROJECTS).json()[0]
    assert (project["id"], project["is_published"]) == (project_id, False)
    assert project["content"]["title"] == {"en": "Landing"}
    assert on_site(admin) == []


def test_publish_puts_the_project_on_the_site(admin: TestClient, session: Session) -> None:
    first, second = picture(session, "First"), picture(session, "Second")
    project_id = create(
        admin,
        title={"en": "Côté pratique"},
        cover=picture(session),
        images=[second, first],
        tags=["Front-end", "Design"],
        year=2025,
    )

    answer = publish(admin, project_id).json()
    assert (answer["is_published"], answer["has_changes"]) == (True, False)
    project = admin.get("/api/projects").json()[0]
    assert (project["slug"], project["year"]) == ("cote-pratique", 2025)
    assert [image["alt"] for image in project["images"]] == ["Second", "First"]
    assert [role["title"] for role in project["roles"]] == ["Front-end", "Design"]


def test_changes_wait_for_publishing(admin: TestClient, session: Session) -> None:
    cover, page = picture(session), picture(session, "Page")
    project_id = create(admin, title={"en": "Old"}, cover=cover, images=[cover, page])
    publish(admin, project_id)
    before = admin.get("/api/projects").json()

    cover["alt"] = {"en": "New cover"}
    save(admin, project_id, title={"en": "New"}, cover=cover, images=[page])
    assert admin.get("/api/projects").json() == before

    publish(admin, project_id)
    project = admin.get("/api/projects").json()[0]
    assert (project["slug"], project["title"]) == ("old", "New")
    assert project["cover"]["alt"] == "New cover"
    assert [image["alt"] for image in project["images"]] == ["Page"]


@pytest.mark.parametrize(
    ("change", "problem"),
    [
        ({"title": {"uk": "Лендінг"}}, "Add a title in English"),
        ({"cover": None}, "Add a cover"),
        ({"cover": {"id": 0}}, "A picture is missing, add it again"),
        ({"home_place": 1}, "Choose a frame for the home page"),
        ({"url": "javascript:alert(1)"}, "The link has to start with https://"),
    ],
)
def test_unfinished_project_is_not_published(
    admin: TestClient, session: Session, change: dict[str, Any], problem: str
) -> None:
    project_id = create(admin, **{"title": {"en": "Landing"}, "cover": picture(session)} | change)

    answer = publish(admin, project_id)
    assert (answer.status_code, answer.json()["detail"]) == (409, problem)
    assert on_site(admin) == []


def test_new_project_takes_the_place_on_the_home_page(admin: TestClient, session: Session) -> None:
    place = {"home_place": 1, "frame": "window"}
    for title in ("Pai", "Portal"):
        publish(admin, create(admin, title={"en": title}, cover=picture(session), **place))

    projects = {project["title"]: project for project in admin.get("/api/projects").json()}
    assert projects["Portal"]["featured"]
    assert not projects["Pai"]["featured"]


def test_order_changes_only_the_order(admin: TestClient, session: Session) -> None:
    ids = [create(admin, title={"en": title}, cover=picture(session)) for title in "ABC"]
    for project_id in ids:
        publish(admin, project_id)
    assert on_site(admin) == ["C", "B", "A"]

    edited = datetime(2026, 12, 1, tzinfo=UTC)
    session.execute(update(Project).values(updated_at=edited))
    assert admin.put(f"{PROJECTS}/order", json=[ids[1], ids[0], ids[2]]).status_code == 204
    assert on_site(admin) == ["B", "A", "C"]
    assert set(session.scalars(select(Project.updated_at))) == {edited}


def test_same_tag_is_not_created_twice(admin: TestClient, session: Session) -> None:
    for tags in (["DevOps"], ["devops", "3D", " 3D "]):
        publish(admin, create(admin, title={"en": "Tags"}, cover=picture(session), tags=tags))

    assert admin.get("/api/admin/tags").json() == ["DevOps", "3D"]


def test_same_title_gets_another_address(admin: TestClient, session: Session) -> None:
    for _ in range(2):
        publish(admin, create(admin, title={"en": "Landing"}, cover=picture(session)))

    slugs = {project["slug"] for project in admin.get("/api/projects").json()}
    assert len(slugs) == 2


def test_deleted_project_leaves_the_site(admin: TestClient, session: Session) -> None:
    project_id = create(admin, title={"en": "Landing"}, cover=picture(session), tags=["3D"])
    publish(admin, project_id)

    assert admin.delete(f"{PROJECTS}/{project_id}").status_code == 204
    assert admin.get(f"{PROJECTS}/{project_id}").status_code == 404
    assert on_site(admin) == []


def test_hidden_project_comes_back_the_same(admin: TestClient, session: Session) -> None:
    project_id = create(admin, title={"en": "Landing"}, cover=picture(session), tags=["3D"])
    publish(admin, project_id)
    before = admin.get("/api/projects").json()

    project = admin.post(f"{PROJECTS}/{project_id}/hide").json()
    assert (project["is_published"], project["content"]["tags"]) == (False, ["3D"])
    assert on_site(admin) == []

    publish(admin, project_id)
    assert admin.get("/api/projects").json() == before
