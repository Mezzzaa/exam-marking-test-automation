from playwright.sync_api import Page, expect


def test_marker_can_save_a_mark(marker_page: Page) -> None:
    marker_page.get_by_label("Mark for Student A", exact=True).fill("85")
    marker_page.get_by_role("button", name="Save mark for Student A").click()

    expect(marker_page.get_by_role("status")).to_have_text("Saved 85 for Student A.")

    row = marker_page.get_by_role("row", name="Student A")
    expect(row.get_by_role("cell", name="85", exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name="A", exact=True)).to_be_visible()
    expect(row.get_by_role("cell", name="Saved", exact=True)).to_be_visible()
