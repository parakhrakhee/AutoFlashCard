# Python dependencies and Docker workflow

## Why both uv and Docker?

- **uv** manages Python packages, virtual environments, and dependency resolution.
- **Docker** packages the API and runs infrastructure consistently.
- **Docker Compose** starts PostgreSQL, Redis, and the API as one local stack.

They complement each other rather than replace one another.

## Dependency source of truth

- `backend/pyproject.toml`: declares direct runtime and development dependencies.
- `backend/uv.lock`: generated lockfile; create it with `uv lock` and commit it.
- `backend/requirements.txt`: pip-compatible runtime dependency list.
- `backend/requirements-dev.txt`: pip-compatible development dependency list.

The requirements files are compatibility exports, not a second source of truth. After creating `uv.lock`, regenerate pinned exports using the commands in the backend README.

## Local development

```bash
cd backend
uv lock
uv sync --group dev
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

## Docker development

From the repository root:

```bash
cp backend/.env.example backend/.env
# Edit backend/.env and set a strong unique JWT_SECRET_KEY
docker compose up --build
```

The Compose API service builds the Dockerfile's `development` target. PostgreSQL and Redis are separate containers with health checks. The backend source is mounted for live reload.

## Production image

```bash
docker build --target production -t autoflash-ai-api:latest ./backend
```

The `production` target installs runtime dependencies only and runs without reload. For a reproducible release, generate and commit `uv.lock`, then enforce locked installs (`uv sync --locked`) in the build pipeline. Use deployment-managed secrets and managed database/cache services or appropriately secured containers.

## Current archive validation note

The backend test suite was run from `backend/` and passed: **7 tests passed**. Docker itself is not installed in the environment where this archive was assembled, so the Compose stack and image build were not executed here. Package-index network access was also unavailable, so `uv.lock` could not be resolved in this environment. Generate it on a machine with package-index access by running `cd backend && uv lock`, then commit the resulting file before relying on locked/reproducible builds.
