from typing import Any

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy import select

from app import schemas
from app.config import settings as config
from app.db import DbSession
from app.models import Certificate, Image, Project, Setting

PICTURE_CACHE = "public, max-age=31536000, s-maxage=86400, immutable"

router = APIRouter(prefix="/api")


def image_data(image: Image | None) -> dict[str, Any] | None:
    if image is None:
        return None
    return {
        "src": image.src,
        "srcset": image.srcset,
        "alt": image.alt,
        "width": image.width,
        "height": image.height,
    }


def project_data(project: Project) -> dict[str, Any]:
    return {
        "slug": project.slug,
        "title": project.title,
        "summary": project.summary,
        "status": {"icon": project.status_icon, "title": project.status}
        if project.status
        else None,
        "roles": [{"icon": tag.icon, "title": tag.name} for tag in project.tags],
        "featured": project.home_place is not None,
        "frame": project.frame,
        "cover": image_data(project.cover),
        "images": [image_data(image) for image in project.images],
        "client": project.client,
        "year": project.year,
        "tools": project.tools,
        "url": project.url,
        "online": project.is_online,
    }


def certificate_data(certificate: Certificate) -> dict[str, Any]:
    return {
        "title": certificate.title,
        "issuer": certificate.issuer,
        "year": certificate.issued_on.year,
        "url": certificate.url,
        "image": image_data(certificate.image),
    }


@router.get("/projects")
def get_projects(session: DbSession, lang: schemas.Language = "en") -> list[schemas.Project]:
    projects = session.scalars(
        select(Project)
        .where(Project.published_at.is_not(None))
        .order_by(Project.home_place.nulls_last(), Project.position, Project.id)
    )
    return [schemas.Project.model_validate(project_data(row), context=lang) for row in projects]


@router.get("/certificates")
def get_certificates(
    session: DbSession, lang: schemas.Language = "en"
) -> list[schemas.Certificate]:
    certificates = session.scalars(
        select(Certificate).order_by(Certificate.position, Certificate.id)
    )
    return [
        schemas.Certificate.model_validate(certificate_data(row), context=lang)
        for row in certificates
    ]


@router.get("/settings")
def get_settings(session: DbSession, lang: schemas.Language = "en") -> schemas.Settings:
    settings = {row.key: row.value for row in session.scalars(select(Setting))}
    if profile := session.get(Setting, "profile"):
        settings["profile"] = profile.value | {"avatar": image_data(profile.image)}
    return schemas.Settings.model_validate(settings, context=lang)


@router.get("/media/{name}")
def get_picture(name: str) -> FileResponse:
    path = config.media_dir / name
    if not path.is_file():
        raise HTTPException(status_code=404, detail="There is no such picture")
    return FileResponse(path, headers={"Cache-Control": PICTURE_CACHE})
