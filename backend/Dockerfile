# uv is used inside the image as well as on developer machines.
FROM ghcr.io/astral-sh/uv:0.10.0 AS uv

FROM python:3.12-slim AS base
COPY --from=uv /uv /uvx /bin/
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"
WORKDIR /app

# Install only runtime dependencies in the production image.
FROM base AS production-dependencies
COPY pyproject.toml ./
RUN uv sync --no-dev --no-install-project

FROM base AS development
COPY pyproject.toml ./
RUN uv sync --group dev --no-install-project
COPY . .
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload"]

FROM base AS production
COPY --from=production-dependencies /app/.venv /app/.venv
COPY . .
EXPOSE 8000
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port 8000"]
