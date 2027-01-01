from fastapi import APIRouter, HTTPException, UploadFile
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin.schemas import Picture, PictureFile
from app.db import DbSession
from app.media import BadPicture, save_picture
from app.models import Image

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
    return picture_file(image)
