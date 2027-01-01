from fastapi import FastAPI, HTTPException

from app import admin, auth, public
from app.db import database_is_ready

app = FastAPI(
    title="Portfolio API",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)
app.include_router(public.router, tags=["site"])
app.include_router(auth.router, tags=["login"])
app.include_router(admin.router)


@app.get("/api/healthz")
def healthz() -> dict[str, str]:
    if not database_is_ready():
        raise HTTPException(status_code=503, detail="Database is unavailable")
    return {"status": "ok"}
