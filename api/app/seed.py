import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import engine
from app.models import Image, Project, Setting, Tag

CONTENT = Path(__file__).parent / "content"
TEXTS = {"name", "role", "tagline", "title", "text"}


def read(name: str) -> Any:
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


def in_english(data: Any) -> Any:
    if isinstance(data, list):
        return [in_english(item) for item in data]
    if isinstance(data, dict):
        return {
            key: {"en": value} if key in TEXTS else in_english(value) for key, value in data.items()
        }
    return data


def seed(session: Session) -> bool:
    if session.scalar(select(Setting).limit(1)):
        return False

    for key, value in read("settings.json").items():
        session.add(Setting(key=key, value=in_english(value)))

    tags: dict[str, Tag] = {}
    for position, item in enumerate(read("projects.json")):
        for role in item["roles"]:
            if role["title"] not in tags:
                tags[role["title"]] = Tag(
                    name={"en": role["title"]}, icon=role["icon"], position=len(tags)
                )
        session.add(
            Project(
                slug=item["slug"],
                title={"en": item["title"]},
                summary={"en": item["summary"]},
                status={"en": item["status"]["title"]},
                status_icon=item["status"]["icon"],
                tags=[tags[role["title"]] for role in item["roles"]],
                frame=item["frame"],
                cover=Image(
                    alt={"en": item["cover"]["alt"]},
                    width=item["cover"]["width"],
                    height=item["cover"]["height"],
                ),
                home_place=position + 1,
                position=position,
                published_at=datetime.now(UTC),
            )
        )

    session.commit()
    return True


if __name__ == "__main__":
    with Session(engine) as session:
        if seed(session):
            print("The content is in the database")
        else:
            print("The database already has content, nothing changed")
