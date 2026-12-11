# AutoFlash AI

AutoFlash AI is a modular-monolith application. This repository provides the first backend milestone: user registration/authentication and private user-owned decks.

## Stack

- FastAPI + Pydantic
- PostgreSQL 16
- SQLAlchemy 2.x + Alembic
- Redis 7 (readiness/infrastructure foundation for future caching and background jobs)
- JWT bearer access tokens + Argon2 password hashing
- **uv** for Python dependency and virtual-environment management
- **Docker + Docker Compose** for reproducible services and container builds
- pytest + HTTPX + Ruff + mypy for development quality checks

## Repository layout

```text
autoflash-ai/
├── docker-compose.yml
├── README.md
└── backend/
    ├── .python-version
    ├── pyproject.toml       # dependency source of truth
    ├── uv.lock              # create with `uv lock` and commit it
    ├── requirements.txt     # pip-compatible runtime dependency list
    ├── requirements-dev.txt
    ├── Dockerfile           # development and production targets
    ├── app/
    ├── alembic/
    └── tests/
```

## Quick start: Docker Compose

Install Docker Desktop (or Docker Engine + the Compose plugin), then from the repository root:

```bash
cp backend/.env.example backend/.env
```

On Windows PowerShell:

```powershell
Copy-Item backend/.env.example backend/.env
```

Edit `backend/.env` and replace `JWT_SECRET_KEY` with a unique random secret of at least 32 bytes. Then start the development stack:

```bash
docker compose up --build
```

Compose starts PostgreSQL and Redis, waits for their health checks, then starts the API in the development image target. The API container applies Alembic migrations and starts Uvicorn with reload enabled. The backend source is mounted into the container for live development.

- API: http://localhost:8000
- Swagger UI: http://localhost:8000/docs
- Liveness: http://localhost:8000/health
- Readiness (checks PostgreSQL and Redis): http://localhost:8000/ready

Stop services with `docker compose down`. Add `-v` only if you intentionally want to delete the local PostgreSQL and Redis volumes.

## Local Python development with uv

Install uv using the official Astral installation instructions, then:

```bash
cd backend
uv lock                 # resolve dependencies and create/update uv.lock
uv sync --group dev     # install runtime + development dependencies
cp .env.example .env
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
uv run mypy app
uv run alembic upgrade head
uv run uvicorn app.main:app --reload
```

Windows PowerShell environment-file copy:

```powershell
Copy-Item .env.example .env
```

Commit both `pyproject.toml` and `uv.lock`. After changing dependencies, run `uv lock` and commit the updated lock file. In CI and reproducible builds, use `uv sync --locked` so dependency drift fails rather than silently changing the environment.

### requirements.txt compatibility

`pyproject.toml` is the source of truth and `uv.lock` is the exact resolved lock. `requirements.txt` and `requirements-dev.txt` are provided for pip-based tooling and compatibility. To refresh a fully pinned pip export after `uv.lock` has been generated:

```bash
uv export --locked --format requirements-txt --no-dev --no-hashes --output-file requirements.txt
uv export --locked --format requirements-txt --group dev --no-hashes --output-file requirements-dev.txt
```

Do not manually maintain duplicate package lists long-term; regenerate exports from the locked uv project when dependencies change.

## Docker production image

The Dockerfile has two targets:

- `development`: installs the `dev` dependency group and runs Uvicorn with reload.
- `production`: installs runtime dependencies only and runs Uvicorn without reload.

Build the production image from the repository root after creating `backend/uv.lock`:

```bash
docker build --target production -t autoflash-ai-api:latest ./backend
```

For fully reproducible image builds, generate and commit `backend/uv.lock` first, then change the Docker dependency installation commands to `uv sync --locked` (the build should fail if the lock and project metadata disagree). Configure production secrets and managed PostgreSQL/Redis endpoints through the deployment platform; do not ship the sample `.env` values.

## API

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/v1/auth/register` | Create account |
| POST | `/api/v1/auth/login` | Obtain JWT (`username` form field is the email) |
| POST | `/api/v1/decks` | Create a deck owned by the authenticated user |
| GET | `/api/v1/decks/{deck_id}` | Retrieve a deck only when owned by the authenticated user |
| GET | `/health` | Liveness check |
| GET | `/ready` | PostgreSQL and Redis readiness check |

Example authenticated deck creation:

```bash
curl -X POST http://localhost:8000/api/v1/decks \
  -H 'Authorization: Bearer YOUR_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"title":"Biology 101","description":"Cell structure"}'
```

## Security and data boundaries

- Passwords are stored as Argon2 hashes; hashes are never returned by API schemas.
- JWTs identify the authenticated account; clients cannot submit an owner ID when creating a deck.
- Deck lookup filters by both deck ID and authenticated owner ID. A foreign deck ID returns the same 404 as a missing deck.
- User deletion cascades to owned decks at the database level.
- Never use the development JWT secret in a deployed environment. Add secret management, TLS, rate limiting, refresh-token rotation, backups, monitoring, and production migration controls before public launch.

## Tests and migrations

The test suite covers registration, duplicate accounts, login failure, authenticated deck creation/retrieval, unauthenticated access, cross-account isolation, and Alembic upgrade/downgrade behavior. The unit/API tests use isolated in-memory SQLite; PostgreSQL integration should also be exercised in CI before production deployment.

```bash
uv run pytest -q
uv run alembic current
uv run alembic upgrade head
```

Generate future revisions with:

```bash
uv run alembic revision --autogenerate -m "describe change"
```

Review generated migrations before committing. Do not use `Base.metadata.create_all()` in production.

## Product privacy boundary

Decks remain independent of uploaded source documents. When ingestion is added, source-file retention must follow the user's explicit retain/delete choice; extracted text and temporary processing data should be deleted after generation, while approved learning materials remain until the user deletes them.

See [DEPENDENCIES_AND_DOCKER.md](DEPENDENCIES_AND_DOCKER.md) for the rationale and workflows for using uv together with Docker.
