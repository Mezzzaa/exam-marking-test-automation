"""The JSON API. Log in first, then send the token as: Authorization: Bearer <token>"""

from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, StrictInt

from app import marking
from app.auth import User

router = APIRouter(prefix="/api", tags=["api"])
bearer = HTTPBearer(auto_error=False)


class LoginBody(BaseModel):
    username: str
    password: str


class MarkBody(BaseModel):
    mark: StrictInt


class ApproveBody(BaseModel):
    version: StrictInt


def current_user(
    request: Request,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> User:
    token = credentials.credentials if credentials else None
    user = request.app.state.accounts.user_for(token)
    if user is None:
        raise HTTPException(401, "Please log in.", headers={"WWW-Authenticate": "Bearer"})
    return user


CurrentUser = Annotated[User, Depends(current_user)]


def require_role(user: User, role: str) -> None:
    if user.role != role:
        raise HTTPException(403, f"Only a {role} can do this.")


@router.post("/login")
def login(request: Request, body: LoginBody) -> dict:
    token = request.app.state.accounts.login(body.username, body.password)
    if token is None:
        raise HTTPException(401, "Wrong username or password.")
    return {"token": token, "role": request.app.state.accounts.user_for(token).role}


@router.get("/marks")
def list_marks(request: Request, user: CurrentUser) -> list[dict]:
    return marking.list_marks(request.app.state.database)


@router.get("/marks/{student_id}")
def get_mark(request: Request, student_id: int, user: CurrentUser) -> dict:
    try:
        return marking.get_mark(request.app.state.database, student_id)
    except marking.MarkingError as error:
        raise HTTPException(error.status_code, error.message) from error


@router.put("/marks/{student_id}")
def save_mark(request: Request, student_id: int, body: MarkBody, user: CurrentUser) -> dict:
    require_role(user, "marker")
    try:
        return marking.save_mark(request.app.state.database, student_id, body.mark, user.username)
    except marking.MarkingError as error:
        raise HTTPException(error.status_code, error.message) from error


@router.post("/marks/{student_id}/approve")
def approve_mark(request: Request, student_id: int, body: ApproveBody, user: CurrentUser) -> dict:
    require_role(user, "supervisor")
    try:
        return marking.approve_mark(
            request.app.state.database, student_id, body.version, user.username
        )
    except marking.MarkingError as error:
        raise HTTPException(error.status_code, error.message) from error
