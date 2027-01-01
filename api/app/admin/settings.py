from fastapi import APIRouter
from sqlalchemy import select

from app.admin.schemas import SettingsContent
from app.db import DbSession
from app.models import Setting

router = APIRouter()


@router.get("/settings")
def get_settings(session: DbSession) -> SettingsContent:
    settings = {row.key: row.value for row in session.scalars(select(Setting))}
    return SettingsContent.model_validate(settings)


@router.put("/settings")
def save_settings(content: SettingsContent, session: DbSession) -> SettingsContent:
    for key, value in content.model_dump().items():
        session.merge(Setting(key=key, value=value))
    session.commit()
    return content
