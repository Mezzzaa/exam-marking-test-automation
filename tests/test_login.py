from playwright.sync_api import Page, expect


def test_marker_can_log_in(page: Page, marker_password: str) -> None:
    page.goto("/login")
    page.get_by_label("Username").fill("marker")
    page.get_by_label("Password").fill(marker_password)
    page.get_by_role("button", name="Log in").click()

    expect(page.get_by_role("heading", name="Enter marks")).to_be_visible()


def test_wrong_password_shows_error(page: Page) -> None:
    page.goto("/login")
    page.get_by_label("Username").fill("marker")
    page.get_by_label("Password").fill("wrong-password")
    page.get_by_role("button", name="Log in").click()

    expect(page.get_by_role("alert")).to_have_text("Wrong username or password.")
