FROM python:3.14-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.14 /uv /bin/
ENV UV_COMPILE_BYTECODE=1 UV_PYTHON_DOWNLOADS=0
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev

FROM python:3.14-slim
RUN useradd --system --no-create-home app && mkdir -p /app/media && chown app /app/media
WORKDIR /app
COPY --from=build /app/.venv .venv
COPY pyproject.toml ./
COPY migrations migrations
COPY app app
ENV PATH="/app/.venv/bin:$PATH"
USER app
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0"]