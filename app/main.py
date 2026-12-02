import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from app.core.logging_config import configure_logging
from app.database.setup import create_tables

from app.routers import (
    users,
    categories,
    transactions,
    auth,
    charts,
    dashboard,
    news,
    pages
)

configure_logging()

logger = logging.getLogger(__name__)

BASE_DIR = Path(__file__).resolve().parent


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Application starting")

    create_tables()

    yield

    logger.info("Application shutting down")


app = FastAPI(lifespan=lifespan)


# Static files
app.mount(
    "/app/static",
    StaticFiles(directory=BASE_DIR / "static"),
    name="static"
)


# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5500"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# API routers
app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(charts.router)
app.include_router(dashboard.router)
app.include_router(news.router)

# Frontend pages
app.include_router(pages.router)