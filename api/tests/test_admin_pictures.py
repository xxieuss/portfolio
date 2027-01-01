from io import BytesIO
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from PIL import ExifTags, Image, ImageCms
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models
from app.config import settings


@pytest.fixture(autouse=True)
def folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(settings, "media_dir", tmp_path)
    return tmp_path


def picture(width: int, height: int, kind: str = "PNG", mode: str = "RGB", **options: Any) -> bytes:
    file = BytesIO()
    Image.new(mode, (width, height)).save(file, kind, **options)
    return file.getvalue()


def upload(admin: TestClient, content: bytes) -> Response:
    return admin.post("/api/admin/pictures", files={"file": content})


def saved(admin: TestClient, content: bytes) -> list[Image.Image]:
    addresses = upload(admin, content).json()["srcset"].split(", ")
    return [Image.open(BytesIO(admin.get(item.split()[0]).content)) for item in addresses]


def test_site_gets_the_picture_in_three_sizes(admin: TestClient) -> None:
    answer = upload(admin, picture(2400, 1200))
    assert (answer.status_code, answer.json()["width"], answer.json()["height"]) == (201, 1920, 960)

    response = admin.get(answer.json()["src"])
    assert response.headers["content-type"] == "image/webp"
    assert "immutable" in response.headers["cache-control"]
    assert admin.get("/api/media/unknown-480.webp").status_code == 404

    sizes = [(image.format, image.size) for image in saved(admin, picture(2400, 1200))]
    assert sizes == [("WEBP", (480, 240)), ("WEBP", (960, 480)), ("WEBP", (1920, 960))]


def test_uploaded_cover_reaches_the_site(admin: TestClient) -> None:
    cover = upload(admin, picture(300, 200)).json()
    project = f"/api/admin/projects/{admin.post('/api/admin/projects').json()['id']}"
    admin.put(project, json={"title": {"en": "Landing"}, "cover": {"id": cover["id"]}})
    admin.post(f"{project}/publish")

    assert admin.get("/api/projects").json()[0]["cover"]["src"] == cover["src"]


@pytest.mark.parametrize(
    ("size", "sizes"), [((300, 200), [(300, 200)]), ((60, 17000), [(58, 16383)])]
)
def test_small_and_very_long_pictures(
    admin: TestClient, size: tuple[int, int], sizes: list[tuple[int, int]]
) -> None:
    assert [image.size for image in saved(admin, picture(*size))] == sizes


def test_phone_photo_is_turned_and_forgets_the_place(admin: TestClient) -> None:
    exif = Image.Exif()
    exif[ExifTags.Base.Orientation] = 6
    exif[ExifTags.Base.GPSInfo] = {ExifTags.GPS.GPSLatitudeRef: "N"}

    (photo,) = saved(admin, picture(400, 300, "JPEG", exif=exif))
    assert photo.size == (300, 400)
    assert not photo.getexif()


def test_transparency_and_colours_stay(admin: TestClient) -> None:
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()

    (logo,) = saved(admin, picture(64, 64, mode="RGBA", icc_profile=profile))
    assert logo.mode == "RGBA"
    assert logo.info["icc_profile"] == profile


@pytest.mark.parametrize(
    ("content", "status"),
    [
        (b'<svg xmlns="http://www.w3.org/2000/svg"></svg>', 422),
        (picture(10, 10, "GIF"), 422),
        (picture(600, 600)[:500], 422),
        (picture(9000, 9000, mode="1"), 422),
        (bytes(10 * 1024 * 1024 + 1), 413),
    ],
    ids=["svg", "gif", "damaged", "81 megapixels", "over 10 MB"],
)
def test_wrong_file_is_refused(
    admin: TestClient, session: Session, folder: Path, content: bytes, status: int
) -> None:
    assert upload(admin, content).status_code == status
    assert not list(folder.iterdir())
    assert session.scalar(select(models.Image)) is None
