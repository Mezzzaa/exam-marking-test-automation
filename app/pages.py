"""The web pages: login, enter marks (marker) and approve marks (supervisor)."""

import re
from pathlib import Path
from typing import Annotated

from fastapi import APIRouter, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from app import marking
from app.auth import User

SESSION_COOKIE = "session"
HOME_PAGES = {"marker": "/marks", "supervisor": "/approvals"}

router = APIRouter(include_in_schema=False, default_response_class=HTMLResponse)
templates = Jinja2Templates(directory=Path(__file__).parent / "templates")


def logged_in_user(request: Request) -> User | None:
    return request.app.state.accounts.user_for(request.cookies.get(SESSION_COOKIE))


def redirect(url: str) -> RedirectResponse:
    # 303 makes the browser load the next page with GET, so refresh can't resend a form.
    return RedirectResponse(url, status_code=303)


def block_wrong_user(request: Request, role: str) -> Response | None:
    """Return a login redirect or a 403 page, or None if this user may continue."""
    user = logged_in_user(request)
    if user is None:
        return redirect("/login")
    if user.role != role:
        return templates.TemplateResponse(
            request, "forbidden.html", {"user": user, "role": role}, status_code=403
        )
    return None


@router.get("/")
def home(request: Request) -> Response:
    user = logged_in_user(request)
    return redirect(HOME_PAGES[user.role] if user else "/login")


@router.get("/login")
def login_page(request: Request) -> Response:
    return templates.TemplateResponse(request, "login.html", {"user": None})


@router.post("/login")
def login(
    request: Request,
    username: Annotated[str, Form()] = "",
    password: Annotated[str, Form()] = "",
) -> Response:
    token = request.app.state.accounts.login(username, password)
    if token is None:
        return templates.TemplateResponse(
            request,
            "login.html",
            {"user": None, "error": "Wrong username or password.", "username": username},
            status_code=401,
        )
    response = redirect("/")
    response.set_cookie(SESSION_COOKIE, token, httponly=True, samesite="strict")
    return response


@router.post("/logout")
def logout(request: Request) -> Response:
    request.app.state.accounts.logout(request.cookies.get(SESSION_COOKIE))
    response = redirect("/login")
    response.delete_cookie(SESSION_COOKIE)
    return response


def done_message(request: Request, action: str, student_id: int | None) -> str | None:
    """Build "Saved 85 for Student A." from the database, not from what was typed."""
    if student_id is None:
        return None
    try:
        row = marking.get_mark(request.app.state.database, student_id)
    except marking.MarkingError:
        return None
    return f"{action} {row['mark']} for {row['student']}." if row["status"] == action else None


def render_marks(request: Request, status_code: int = 200, **extra: object) -> Response:
    context = {
        "user": logged_in_user(request),
        "rows": marking.list_marks(request.app.state.database),
        **extra,
    }
    return templates.TemplateResponse(request, "marks.html", context, status_code=status_code)


@router.get("/marks")
def marks_page(request: Request, saved: int | None = None) -> Response:
    return block_wrong_user(request, "marker") or render_marks(
        request, message=done_message(request, "Saved", saved)
    )


@router.post("/marks")
def save_mark(
    request: Request, student_id: Annotated[int, Form()], mark: Annotated[str, Form()] = ""
) -> Response:
    blocked = block_wrong_user(request, "marker")
    if blocked:
        return blocked
    typed = mark.strip()
    try:
        if not re.fullmatch(r"-?[0-9]{1,9}", typed):
            raise marking.MarkingError(422, marking.MARK_RANGE_MESSAGE)
        user = logged_in_user(request)
        marking.save_mark(request.app.state.database, student_id, int(typed), user.username)
    except marking.MarkingError as error:
        return render_marks(
            request, error.status_code, error=error.message, error_id=student_id, typed=typed
        )
    return redirect(f"/marks?saved={student_id}")


def render_approvals(request: Request, status_code: int = 200, **extra: object) -> Response:
    context = {
        "user": logged_in_user(request),
        "rows": marking.list_marks(request.app.state.database),
        **extra,
    }
    return templates.TemplateResponse(request, "approvals.html", context, status_code=status_code)


@router.get("/approvals")
def approvals_page(request: Request, approved: int | None = None) -> Response:
    return block_wrong_user(request, "supervisor") or render_approvals(
        request, message=done_message(request, "Approved", approved)
    )


@router.post("/approvals")
def approve_mark(
    request: Request, student_id: Annotated[int, Form()], version: Annotated[int, Form()]
) -> Response:
    blocked = block_wrong_user(request, "supervisor")
    if blocked:
        return blocked
    try:
        user = logged_in_user(request)
        marking.approve_mark(request.app.state.database, student_id, version, user.username)
    except marking.MarkingError as error:
        return render_approvals(request, error.status_code, error=error.message)
    return redirect(f"/approvals?approved={student_id}")
