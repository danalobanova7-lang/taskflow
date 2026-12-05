from logging import getLogger
from contextlib import asynccontextmanager
from app.logging_setup import configure_logging
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import API_TITLE, API_VERSION
from app.database import get_session
from app.errors import integrity_error_handler
from app.routers import comments, labels, projects, tasks, users

configure_logging()
logger = getLogger(__name__)


@asynccontextmanager
async def lifespan(app):
    logger.info("Starting TaskFlow API")
    yield


app = FastAPI(lifespan=lifespan, title=API_TITLE, version=API_VERSION)
app.add_exception_handler(IntegrityError, integrity_error_handler)

app.include_router(users.router, prefix="/v1")
app.include_router(projects.router, prefix="/v1")
app.include_router(labels.router, prefix="/v1")
app.include_router(tasks.router, prefix="/v1")
app.include_router(comments.router, prefix="/v1")


@app.get("/health", tags=["service"])
def health(session: Session = Depends(get_session)) -> dict[str, str]:
    try:
        session.execute(text("select 1"))
    except SQLAlchemyError:
        logger.critical("Database health check failed", exc_info=True)
        return JSONResponse(status_code=503, content={"status": "unavailable"})
    return {"status": "ok"}


@app.exception_handler(SQLAlchemyError)
async def database_error(request, exc):
    logger.error(
        "Database operation failed", exc_info=(type(exc), exc, exc.__traceback__)
    )
    return JSONResponse(
        status_code=500, content={"detail": "database operation failed"}
    )


@app.middleware("http")
async def log_request(request, call_next):
    logger.debug("Handling request")
    response = await call_next(request)
    route = request.scope.get("route")
    path = getattr(route, "path", "unknown")
    if 400 <= response.status_code < 500:
        logger.warning("Rejected %s: %d", path, response.status_code)
    elif response.status_code < 400:
        logger.info("Completed %s: %d", path, response.status_code)
    return response
