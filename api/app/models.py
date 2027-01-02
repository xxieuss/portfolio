from datetime import date, datetime
from typing import Any, ClassVar

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    MetaData,
    SmallInteger,
    Text,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from app.media import widths

Texts = dict[str, str]
Json = dict[str, Any]


class Base(DeclarativeBase):
    metadata = MetaData(
        naming_convention={
            "pk": "pk_%(table_name)s",
            "fk": "fk_%(table_name)s_%(column_0_name)s",
            "uq": "uq_%(table_name)s_%(column_0_name)s",
            "ck": "ck_%(table_name)s_%(constraint_name)s",
        }
    )
    type_annotation_map: ClassVar = {
        str: Text,
        datetime: DateTime(timezone=True),
        Texts: JSONB(none_as_null=True),
        Json: JSONB(none_as_null=True),
    }


class Image(Base):
    __tablename__ = "images"

    id: Mapped[int] = mapped_column(primary_key=True)
    file: Mapped[str | None] = mapped_column(unique=True)
    alt: Mapped[Texts] = mapped_column(server_default="{}")
    width: Mapped[int]
    height: Mapped[int]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())

    def address(self, width: int) -> str:
        return f"/api/media/{self.file}-{width}.webp"

    @property
    def src(self) -> str | None:
        return self.address(self.width) if self.file else None

    @property
    def srcset(self) -> str | None:
        if not self.file:
            return None
        return ", ".join(f"{self.address(width)} {width}w" for width in widths(self.width))


class Project(Base):
    __tablename__ = "projects"
    __table_args__ = (
        CheckConstraint("frame IN ('window', 'lens', 'board')", name="frame"),
        CheckConstraint("home_place BETWEEN 1 AND 3", name="home_place"),
        CheckConstraint(
            "published_at IS NULL OR ("
            "slug IS NOT NULL AND coalesce(title ->> 'en', '') <> '' AND cover_id IS NOT NULL)",
            name="ready_to_publish",
        ),
        Index(
            "uq_projects_home_place",
            "home_place",
            unique=True,
            postgresql_where=text("published_at IS NOT NULL"),
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str | None] = mapped_column(unique=True)
    title: Mapped[Texts] = mapped_column(server_default="{}")
    summary: Mapped[Texts] = mapped_column(server_default="{}")
    status: Mapped[Texts | None]
    status_icon: Mapped[str | None]
    client: Mapped[Texts | None]
    year: Mapped[int | None] = mapped_column(SmallInteger)
    tools: Mapped[str | None]
    url: Mapped[str | None]
    is_online: Mapped[bool] = mapped_column(server_default="true")
    frame: Mapped[str | None]
    cover_id: Mapped[int | None] = mapped_column(ForeignKey("images.id"))
    cover_crop: Mapped[Json | None]
    home_place: Mapped[int | None] = mapped_column(SmallInteger)
    position: Mapped[int] = mapped_column(server_default="0")
    draft: Mapped[Json | None]
    published_at: Mapped[datetime | None]
    updated_at: Mapped[datetime] = mapped_column(server_default=func.now(), onupdate=func.now())
    cover: Mapped[Image | None] = relationship(lazy="joined")
    images: Mapped[list[Image]] = relationship(
        secondary="project_images", order_by="ProjectImage.position", lazy="selectin"
    )
    tags: Mapped[list[Tag]] = relationship(
        secondary="project_tags", order_by="Tag.position", lazy="selectin"
    )


class ProjectImage(Base):
    __tablename__ = "project_images"

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    image_id: Mapped[int] = mapped_column(
        ForeignKey("images.id", ondelete="CASCADE"), primary_key=True
    )
    position: Mapped[int] = mapped_column(server_default="0")


class Tag(Base):
    __tablename__ = "tags"
    __table_args__ = (Index("uq_tags_name", text("(name ->> 'en')"), unique=True),)

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[Texts]
    icon: Mapped[str | None]
    position: Mapped[int] = mapped_column(server_default="0")


class ProjectTag(Base):
    __tablename__ = "project_tags"

    project_id: Mapped[int] = mapped_column(
        ForeignKey("projects.id", ondelete="CASCADE"), primary_key=True
    )
    tag_id: Mapped[int] = mapped_column(ForeignKey("tags.id", ondelete="CASCADE"), primary_key=True)


class Certificate(Base):
    __tablename__ = "certificates"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[Texts]
    issuer: Mapped[str]
    issued_on: Mapped[date]
    url: Mapped[str | None]
    image_id: Mapped[int | None] = mapped_column(ForeignKey("images.id"))
    position: Mapped[int] = mapped_column(server_default="0")
    image: Mapped[Image | None] = relationship(lazy="joined")


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str]
    email: Mapped[str]
    text: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    read_at: Mapped[datetime | None]


class Setting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(primary_key=True)
    value: Mapped[Any] = mapped_column(JSONB(none_as_null=True), nullable=False)
    image_id: Mapped[int | None] = mapped_column(ForeignKey("images.id"))

    image: Mapped[Image | None] = relationship(lazy="joined")


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(unique=True)
    password_hash: Mapped[str]


class LoginSession(Base):
    __tablename__ = "sessions"

    token_hash: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"))
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
    expires_at: Mapped[datetime]


class LoginAttempt(Base):
    __tablename__ = "login_attempts"

    id: Mapped[int] = mapped_column(primary_key=True)
    ip: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(server_default=func.now())
