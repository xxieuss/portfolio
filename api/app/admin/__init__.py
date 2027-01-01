from fastapi import APIRouter, Depends

from app.admin import certificates, pictures, projects, settings
from app.auth import require_admin

router = APIRouter(prefix="/api/admin", dependencies=[Depends(require_admin)])
router.include_router(projects.router, tags=["projects"])
router.include_router(pictures.router, tags=["pictures"])
router.include_router(certificates.router, tags=["certificates"])
router.include_router(settings.router, tags=["settings"])
