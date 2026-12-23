"""Build the app: database, login, API and web pages."""

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app import api, pages
from app.auth import Accounts
from app.database import reset_database

APP_DIR = Path(__file__).parent
DEFAULT_DATABASE = APP_DIR.parent / "exam_marking.db"


def create_app(database: Path = DEFAULT_DATABASE) -> FastAPI:
    """Create the app with fresh demo data. Tests can pass their own database path."""
    app = FastAPI(title="Exam Marking Practice App")
    app.state.database = database
    app.state.accounts = Accounts()
    reset_database(database)

    app.mount("/static", StaticFiles(directory=APP_DIR / "static"), name="static")
    app.include_router(api.router)
    app.include_router(pages.router)
    return app
