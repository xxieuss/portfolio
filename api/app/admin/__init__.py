from fastapi import APIRouter, Depends

from app.admin import projects
from app.auth import require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(projects.router)
