from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, Field, StringConstraints

from app.schemas import Language

Texts = dict[Language, str]
TagName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]


class Picture(BaseModel):
    id: int
    alt: Texts = {}


class PictureFile(BaseModel):
    id: int
    src: str | None
    width: int
    height: int


class Crop(BaseModel):
    x: float = Field(ge=0, le=100)
    y: float = Field(ge=0, le=100)
    zoom: float = Field(ge=1, le=3)


class ProjectContent(BaseModel):
    title: Texts = {}
    summary: Texts = {}
    status: Texts | None = None
    status_icon: str | None = None
    client: Texts | None = None
    year: int | None = Field(default=None, ge=1, le=9999)
    tools: str | None = None
    url: str | None = None
    is_online: bool = True
    frame: Literal["window", "lens", "board"] | None = None
    cover: Picture | None = None
    cover_crop: Crop | None = None
    home_place: Literal[1, 2, 3] | None = None
    images: list[Picture] = Field(default=[], max_length=10)
    tags: list[TagName] = []


class ProjectData(BaseModel):
    id: int
    is_published: bool
    has_changes: bool
    updated_at: datetime
    content: ProjectContent
    pictures: list[PictureFile]
