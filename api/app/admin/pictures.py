from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, HTTPException, UploadFile
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from app.admin.schemas import Picture, PictureFile, ProjectContent
from app.db import DbSession
from app.media import BadPicture, delete_picture, save_picture
from app.models import Certificate, Image, Project, ProjectImage, Setting

MAX_SIZE = 10 * 1024 * 1024

router = APIRouter()


def picture_file(image: Image) -> PictureFile:
    return PictureFile(
        id=image.id,
        src=image.src,
        srcset=image.srcset,
        width=image.width,
        height=image.height,
    )


def save_alts(pictures: list[Picture], session: Session) -> None:
    alts = {picture.id: picture.alt for picture in pictures}
    images = session.scalars(select(Image).where(Image.id.in_(alts))).all()
    if len(images) < len(alts):
        raise HTTPException(status_code=409, detail="A picture is missing, add it again")
    for image in images:
        image.alt = alts[image.id]


def delete_unused(session: Session) -> None:
    used: set[int] = set()
    for column in (Project.cover_id, ProjectImage.image_id, Certificate.image_id, Setting.image_id):
        used.update(session.scalars(select(column).where(column.is_not(None))))
    for draft in session.scalars(select(Project.draft).where(Project.draft.is_not(None))):
        content = ProjectContent.model_validate(draft)
        used.update(picture.id for picture in (content.cover, *content.images) if picture)

    day_ago = datetime.now(UTC) - timedelta(days=1)
    unused = delete(Image).where(Image.created_at < day_ago, Image.id.not_in(used))
    files = session.scalars(unused.returning(Image.file)).all()
    session.commit()
    for file in filter(None, files):
        delete_picture(file)


@router.post("/pictures", status_code=201)
def upload_picture(file: UploadFile, session: DbSession) -> PictureFile:
    if file.size > MAX_SIZE:
        raise HTTPException(status_code=413, detail="The picture is larger than 10 MB")
    try:
        name, width, height = save_picture(file.file)
    except BadPicture as error:
        raise HTTPException(status_code=422, detail=str(error)) from error
    image = Image(file=name, width=width, height=height)
    session.add(image)
    session.commit()
    delete_unused(session)
    return picture_file(image)
