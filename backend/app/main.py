from fastapi import FastAPI
from fastapi.responses import JSONResponse
from redis.exceptions import RedisError
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from app.api.routes import auth, decks
from app.core.config import settings

app = FastAPI(title=settings.app_name, version="0.1.0")
app.include_router(auth.router, prefix=settings.api_v1_prefix)
app.include_router(decks.router, prefix=settings.api_v1_prefix)


@app.get("/health", tags=["health"])
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/ready", tags=["health"])
def ready() -> JSONResponse:
    try:
        from redis import Redis

        from app.db.session import engine

        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        client = Redis.from_url(settings.redis_url, socket_connect_timeout=1, socket_timeout=1)
        client.ping()
        client.close()
    except (OperationalError, RedisError):
        return JSONResponse(
            status_code=503,
            content={"status": "not_ready", "database_or_redis": "unavailable"},
        )
    return JSONResponse(content={"status": "ready", "database": "ok", "redis": "ok"})
