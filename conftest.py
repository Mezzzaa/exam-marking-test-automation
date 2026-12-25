"""Shared fixtures: start the app for the tests and give every test fresh data."""

import os
import socket
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
import uvicorn
from dotenv import load_dotenv
from playwright.sync_api import APIRequestContext, BrowserContext, Page, Playwright, expect

from app.database import reset_database
from app.main import create_app

load_dotenv()


@pytest.fixture(scope="session")
def database(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A separate database file, so the tests never touch exam_marking.db."""
    return tmp_path_factory.mktemp("database") / "test.db"


@pytest.fixture(scope="session")
def base_url(database: Path) -> Iterator[str]:
    """Start the app once on a free port. page.goto("/login") uses this address."""
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        sock.listen()
        server = uvicorn.Server(uvicorn.Config(create_app(database), log_level="warning"))
        thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]}, daemon=True)
        thread.start()

        deadline = time.monotonic() + 10
        while not server.started:
            if not thread.is_alive() or time.monotonic() > deadline:
                raise RuntimeError("The app did not start.")
            time.sleep(0.05)  # waits for the server to start, not for a page

        yield f"http://127.0.0.1:{sock.getsockname()[1]}"

        server.should_exit = True
        thread.join(timeout=10)


@pytest.fixture(autouse=True)
def fresh_data(base_url: str, database: Path) -> None:
    """Reset the data before every test, so no test depends on another one."""
    reset_database(database)


@pytest.fixture(scope="session")
def marker_password() -> str:
    """The marker's password from .env, so it isn't written in the tests."""
    return os.environ["MARKER_PASSWORD"]


@pytest.fixture(scope="session")
def supervisor_password() -> str:
    """The supervisor's password from .env."""
    return os.environ["SUPERVISOR_PASSWORD"]


@pytest.fixture
def marker_page(page: Page, marker_password: str) -> Page:
    """A page where the marker is already logged in."""
    log_in(page, "marker", marker_password)
    expect(page.get_by_role("heading", name="Enter marks")).to_be_visible()
    return page


@pytest.fixture
def supervisor_page(new_context: Callable[..., BrowserContext], supervisor_password: str) -> Page:
    """A page where the supervisor is logged in.

    It has its own browser context, like an incognito window, so the marker
    and the supervisor can be logged in at the same time.
    """
    page = new_context().new_page()
    log_in(page, "supervisor", supervisor_password)
    expect(page.get_by_role("heading", name="Approve marks")).to_be_visible()
    return page


def log_in(page: Page, username: str, password: str) -> None:
    """Fill in the login page and submit it."""
    page.goto("/login")
    page.get_by_label("Username").fill(username)
    page.get_by_label("Password").fill(password)
    page.get_by_role("button", name="Log in").click()


@pytest.fixture
def anonymous_api(playwright: Playwright, base_url: str) -> Iterator[APIRequestContext]:
    """An API client that is not logged in."""
    api = playwright.request.new_context(base_url=base_url)
    yield api
    api.dispose()


@pytest.fixture
def marker_api(
    playwright: Playwright, base_url: str, anonymous_api: APIRequestContext, marker_password: str
) -> Iterator[APIRequestContext]:
    """An API client that is already logged in as marker. No browser is opened."""
    token = get_token(anonymous_api, "marker", marker_password)
    api = playwright.request.new_context(
        base_url=base_url, extra_http_headers={"Authorization": f"Bearer {token}"}
    )
    yield api
    api.dispose()


@pytest.fixture
def supervisor_api(
    playwright: Playwright,
    base_url: str,
    anonymous_api: APIRequestContext,
    supervisor_password: str,
) -> Iterator[APIRequestContext]:
    """An API client that is already logged in as supervisor."""
    token = get_token(anonymous_api, "supervisor", supervisor_password)
    api = playwright.request.new_context(
        base_url=base_url, extra_http_headers={"Authorization": f"Bearer {token}"}
    )
    yield api
    api.dispose()


def get_token(api: APIRequestContext, username: str, password: str) -> str:
    """Log in with the API and return the token."""
    response = api.post("/api/login", data={"username": username, "password": password})
    expect(response).to_be_ok()
    return response.json()["token"]
