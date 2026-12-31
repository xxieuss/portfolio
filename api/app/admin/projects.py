import re
import unicodedata
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from app.admin.schemas import Picture, PictureFile, ProjectContent, ProjectData
from app.db import DbSession
from app.models import Image, Project, ProjectImage, Tag

COLUMNS = ProjectContent.model_fields.keys() - {"cover", "images", "tags"}

router = APIRouter()


def find_project(project_id: int, session: DbSession) -> Project:
    project = session.get(Project, project_id)
    if project is None:
        raise HTTPException(status_code=404, detail="There is no such project")
    return project


FoundProject = Annotated[Project, Depends(find_project)]


def project_content(project: Project) -> ProjectContent:
    if project.draft is not None:
        return ProjectContent.model_validate(project.draft)
    return ProjectContent(
        **{column: getattr(project, column) for column in COLUMNS},
        cover=Picture(id=project.cover.id, alt=project.cover.alt) if project.cover else None,
        images=[Picture(id=image.id, alt=image.alt) for image in project.images],
        tags=[tag.name["en"] for tag in project.tags],
    )


def project_data(project: Project, session: Session) -> ProjectData:
    content = project_content(project)
    ids = [picture.id for picture in (content.cover, *content.images) if picture]
    return ProjectData(
        id=project.id,
        is_published=project.published_at is not None,
        has_changes=project.draft is not None,
        updated_at=project.updated_at,
        content=content,
        pictures=[
            PictureFile(id=image.id, src=image.file, width=image.width, height=image.height)
            for image in session.scalars(select(Image).where(Image.id.in_(ids)))
        ],
    )


def check_ready(content: ProjectContent) -> None:
    problem = None
    if not content.title.get("en", "").strip():
        problem = "Add a title in English"
    elif content.cover is None:
        problem = "Add a cover"
    elif content.home_place and content.frame is None:
        problem = "Choose a frame for the home page"
    elif content.url and not re.match(r"https?://\w", content.url):
        problem = "The link has to start with https://"
    if problem:
        raise HTTPException(status_code=409, detail=problem)


def make_slug(project: Project, session: Session) -> str:
    title = unicodedata.normalize("NFKD", project.title["en"]).encode("ascii", "ignore").decode()
    slug = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-") or "project"
    taken = session.scalar(select(Project.id).where(Project.slug == slug))
    return f"{slug}-{project.id}" if taken else slug


def find_tags(names: list[str], session: Session) -> list[Tag]:
    tags = {tag.name["en"].lower(): tag for tag in session.scalars(select(Tag))}
    position = max((tag.position for tag in tags.values()), default=-1)
    for name in names:
        if name.lower() not in tags:
            position += 1
            tags[name.lower()] = Tag(name={"en": name}, position=position)
    return [tags[name] for name in dict.fromkeys(name.lower() for name in names)]


def set_pictures(project: Project, content: ProjectContent, session: Session) -> None:
    alts = {picture.id: picture.alt for picture in (content.cover, *content.images)}
    images = session.scalars(select(Image).where(Image.id.in_(alts))).all()
    if len(images) < len(alts):
        raise HTTPException(status_code=409, detail="A picture is missing, add it again")
    for image in images:
        image.alt = alts[image.id]

    project.cover_id = content.cover.id
    session.execute(delete(ProjectImage).where(ProjectImage.project_id == project.id))
    gallery = dict.fromkeys(picture.id for picture in content.images)
    session.add_all(
        ProjectImage(project_id=project.id, image_id=image_id, position=position)
        for position, image_id in enumerate(gallery)
    )


@router.get("/projects")
def list_projects(session: DbSession) -> list[ProjectData]:
    projects = session.scalars(select(Project).order_by(Project.position, Project.id))
    return [project_data(project, session) for project in projects]


@router.post("/projects", status_code=201)
def create_project(session: DbSession) -> ProjectData:
    first = session.scalar(select(func.min(Project.position))) or 0
    project = Project(position=first - 1, draft=ProjectContent().model_dump())
    session.add(project)
    session.commit()
    return project_data(project, session)


@router.put("/projects/order", status_code=204)
def order_projects(ids: list[int], session: DbSession) -> None:
    for position, project_id in enumerate(ids):
        session.execute(
            update(Project)
            .where(Project.id == project_id)
            .values(position=position, updated_at=Project.updated_at)
        )
    session.commit()


@router.get("/projects/{project_id}")
def get_project(project: FoundProject, session: DbSession) -> ProjectData:
    return project_data(project, session)


@router.put("/projects/{project_id}")
def save_draft(project: FoundProject, content: ProjectContent, session: DbSession) -> ProjectData:
    project.draft = content.model_dump()
    session.commit()
    return project_data(project, session)


@router.post("/projects/{project_id}/publish")
def publish_project(project: FoundProject, session: DbSession) -> ProjectData:
    content = project_content(project)
    check_ready(content)

    if content.home_place:
        session.execute(
            update(Project)
            .where(Project.home_place == content.home_place, Project.id != project.id)
            .values(home_place=None, updated_at=Project.updated_at)
        )
    for column, value in content.model_dump(include=COLUMNS).items():
        setattr(project, column, value)
    project.tags = find_tags(content.tags, session)
    set_pictures(project, content, session)
    project.slug = project.slug or make_slug(project, session)
    project.published_at = datetime.now(UTC)
    project.draft = None
    session.commit()
    return project_data(project, session)


@router.delete("/projects/{project_id}", status_code=204)
def delete_project(project: FoundProject, session: DbSession) -> None:
    session.delete(project)
    session.commit()


@router.get("/tags")
def list_tags(session: DbSession) -> list[str]:
    return [tag.name["en"] for tag in session.scalars(select(Tag).order_by(Tag.position))]
