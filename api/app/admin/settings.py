from fastapi import APIRouter
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.admin.pictures import picture_file, save_alts
from app.admin.schemas import Picture, SettingsContent, SettingsData
from app.db import DbSession
from app.models import Setting

router = APIRouter()


def settings_data(session: Session) -> SettingsData:
    settings = {row.key: row.value for row in session.scalars(select(Setting))}
    image = session.get_one(Setting, "profile").image
    avatar = Picture(id=image.id, alt=image.alt) if image else None
    settings["profile"] = settings["profile"] | {"avatar": avatar}
    return SettingsData(
        content=SettingsContent.model_validate(settings),
        avatar=picture_file(image) if image else None,
    )


@router.get("/settings")
def get_settings(session: DbSession) -> SettingsData:
    return settings_data(session)


@router.put("/settings")
def save_settings(content: SettingsContent, session: DbSession) -> SettingsData:
    avatar = content.profile.avatar
    save_alts([avatar] if avatar else [], session)
    for key, value in content.model_dump(exclude={"profile": {"avatar"}}).items():
        session.merge(Setting(key=key, value=value))
    session.get_one(Setting, "profile").image_id = avatar.id if avatar else None
    session.commit()
    return settings_data(session)
