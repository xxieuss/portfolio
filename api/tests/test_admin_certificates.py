from typing import Any

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models import Image

CERTIFICATES = "/api/admin/certificates"


def certificate(title: str = "DevOps", **fields: Any) -> dict[str, Any]:
    return {"title": {"en": title}, "issuer": "SoftServe", "issued_on": "2026-06-01"} | fields


def on_site(admin: TestClient) -> list[str]:
    return [item["title"] for item in admin.get("/api/certificates").json()]


def test_certificate_appears_on_the_site(admin: TestClient, session: Session) -> None:
    image = Image(file="devops", width=400, height=300)
    session.add(image)
    session.commit()
    content = certificate(
        url="https://example.com", image={"id": image.id, "alt": {"en": "Diploma"}}
    )

    answer = admin.post(CERTIFICATES, json=content)
    assert (answer.status_code, answer.json()["content"]) == (201, content)
    assert admin.get("/api/certificates").json() == [
        {
            "title": "DevOps",
            "issuer": "SoftServe",
            "year": 2026,
            "url": "https://example.com",
            "image": {
                "src": "/api/media/devops-400.webp",
                "srcset": "/api/media/devops-400.webp 400w",
                "alt": "Diploma",
                "width": 400,
                "height": 300,
            },
        }
    ]


def test_certificates_change_move_and_leave(admin: TestClient) -> None:
    ids = [admin.post(CERTIFICATES, json=certificate(title)).json()["id"] for title in "ABC"]
    assert on_site(admin) == ["A", "B", "C"]

    admin.put(f"{CERTIFICATES}/{ids[0]}", json=certificate("New A"))
    admin.put(f"{CERTIFICATES}/order", json=[ids[2], ids[0], ids[1]])
    assert on_site(admin) == ["C", "New A", "B"]
    assert [item["id"] for item in admin.get(CERTIFICATES).json()] == [ids[2], ids[0], ids[1]]

    admin.delete(f"{CERTIFICATES}/{ids[2]}")
    assert on_site(admin) == ["New A", "B"]
    assert admin.delete(f"{CERTIFICATES}/{ids[2]}").status_code == 404


@pytest.mark.parametrize(
    ("change", "status"),
    [
        ({"title": {"uk": "Сертифікат"}}, 422),
        ({"url": "javascript:alert(1)"}, 422),
        ({"image": {"id": 0}}, 409),
    ],
)
def test_wrong_certificate_is_not_saved(
    admin: TestClient, change: dict[str, Any], status: int
) -> None:
    assert admin.post(CERTIFICATES, json=certificate() | change).status_code == status
    assert on_site(admin) == []
