"""Login and roles for the two demo accounts."""

import os
import secrets
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class User:
    username: str
    role: str


class Accounts:
    """Checks passwords and remembers who is logged in until the app stops."""

    def __init__(self) -> None:
        load_dotenv()
        self._passwords = {
            "marker": _required("MARKER_PASSWORD"),
            "supervisor": _required("SUPERVISOR_PASSWORD"),
        }
        self._sessions: dict[str, User] = {}

    def login(self, username: str, password: str) -> str | None:
        """Return a new session token, or None if the login is wrong."""
        expected = self._passwords.get(username)
        if expected is None or not secrets.compare_digest(expected.encode(), password.encode()):
            return None
        token = secrets.token_urlsafe(32)
        # In this app each role has one account, named after the role.
        self._sessions[token] = User(username=username, role=username)
        return token

    def user_for(self, token: str | None) -> User | None:
        return self._sessions.get(token) if token else None

    def logout(self, token: str | None) -> None:
        if token:
            self._sessions.pop(token, None)


def _required(name: str) -> str:
    value = os.getenv(name)
    if not value:
        raise RuntimeError(f"{name} is not set. Copy .env.example to .env, then start again.")
    return value
