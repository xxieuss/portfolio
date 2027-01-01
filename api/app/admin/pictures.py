from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin.schemas import Picture, PictureFile
from app.models import Image


def picture_file(image: Image) -> PictureFile:
    return PictureFile(id=image.id, src=image.file, width=image.width, height=image.height)


def save_alts(pictures: list[Picture], session: Session) -> None:
    alts = {picture.id: picture.alt for picture in pictures}
    images = session.scalars(select(Image).where(Image.id.in_(alts))).all()
    if len(images) < len(alts):
        raise HTTPException(status_code=409, detail="A picture is missing, add it again")
    for image in images:
        image.alt = alts[image.id]
