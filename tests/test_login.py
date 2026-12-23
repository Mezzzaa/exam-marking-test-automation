from playwright.sync_api import Page, expect


def test_marker_can_log_in(page: Page, marker_password: str) -> None:
    page.goto("/login")
    page.get_by_label("Username").fill("marker")
    page.get_by_label("Password").fill(marker_password)
    page.get_by_role("button", name="Log in").click()

    expect(page.get_by_role("heading", name="Enter marks")).to_be_visible()
