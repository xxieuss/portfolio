from datetime import date, datetime
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, Field, StringConstraints

from app.schemas import Language

Texts = dict[Language, str]


def need_english(texts: Texts) -> Texts:
    if not texts.get("en", "").strip():
        raise ValueError("Add the text in English")
    return texts


Title = Annotated[Texts, AfterValidator(need_english)]
TagName = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]
WebAddress = Annotated[str, StringConstraints(pattern=r"^https?://\w")]
AnyAddress = Annotated[str, StringConstraints(pattern=r"^(https?://|mailto:|#)\w")]


class Picture(BaseModel):
    id: int
    alt: Texts = {}


class PictureFile(BaseModel):
    id: int
    src: str | None
    srcset: str | None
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


class CertificateContent(BaseModel):
    title: Title
    issuer: str
    issued_on: date
    url: WebAddress | None = None
    image: Picture | None = None


class CertificateData(BaseModel):
    id: int
    content: CertificateContent
    picture: PictureFile | None


class LinkContent(BaseModel):
    title: Title
    url: AnyAddress | None


class ChapterContent(BaseModel):
    title: Title
    text: Texts
    now: bool = False


class ProfileContent(BaseModel):
    name: Title
    role: Texts
    tagline: Texts
    avatar: Picture | None
    path: list[ChapterContent]


class SkillContent(BaseModel):
    icon: str
    title: Title
    text: Texts
    link: LinkContent | None


class SettingsContent(BaseModel):
    profile: ProfileContent
    skills: list[SkillContent]
    links: list[LinkContent]


class SettingsData(BaseModel):
    content: SettingsContent
    avatar: PictureFile | None
