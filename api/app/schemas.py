from typing import Annotated, Literal

from pydantic import BaseModel, BeforeValidator, ValidationInfo

Language = Literal["en", "uk", "fr"]


def translate(texts: dict[str, str], info: ValidationInfo) -> str:
    return texts.get(info.context) or texts.get("en", "")


Text = Annotated[str, BeforeValidator(translate)]


class Image(BaseModel):
    src: str | None
    srcset: str | None
    alt: Text
    width: int
    height: int


class Link(BaseModel):
    title: Text
    url: str | None


class Label(BaseModel):
    icon: str | None
    title: Text


class Project(BaseModel):
    slug: str
    title: Text
    summary: Text
    status: Label | None
    roles: list[Label]
    featured: bool
    frame: str | None
    cover: Image | None
    images: list[Image]
    client: Text | None
    year: int | None
    tools: str | None
    url: str | None
    online: bool


class Certificate(BaseModel):
    title: Text
    issuer: str
    year: int
    url: str | None
    image: Image | None


class Chapter(BaseModel):
    title: Text
    text: Text
    now: bool = False


class Profile(BaseModel):
    name: Text = ""
    role: Text = ""
    tagline: Text = ""
    avatar: Image | None = None
    path: list[Chapter] = []


class Skill(BaseModel):
    icon: str
    title: Text
    text: Text
    link: Link | None


class Settings(BaseModel):
    profile: Profile = Profile()
    skills: list[Skill] = []
    links: list[Link] = []
