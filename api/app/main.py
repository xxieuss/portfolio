from fastapi import FastAPI

app = FastAPI(
    title="Portfolio API",
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)


@app.get("/api/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}