from datetime import date, timedelta


def test_homepage_can_filter_hotel_list(live_server, page):
    page.goto(live_server)

    page.get_by_label("Город").select_option(label="Tampere")
    page.get_by_role("button", name="Найти отель").click()

    assert page.get_by_role("heading", name="Pine & Lake").is_visible()
    assert page.get_by_role("heading", name="Aurora Hotel").count() == 0


def test_guest_can_complete_a_room_booking(live_server, page):
    page.goto(live_server)
    check_in = (date.today() + timedelta(days=30)).isoformat()
    check_out = (date.today() + timedelta(days=32)).isoformat()
    page.locator('input[name="check_in"]').first.fill(check_in)
    page.locator('input[name="check_out"]').first.fill(check_out)
    page.get_by_role("button", name="Найти отель").click()
    page.get_by_label("Ваше имя").first.fill("Playwright Guest")
    page.get_by_label("Email").first.fill("playwright@example.com")
    page.get_by_role("button", name="Забронировать").first.click()

    assert page.get_by_role("heading", name="Бронирование подтверждено").is_visible()
    assert page.get_by_text("Playwright Guest").is_visible()
    assert page.get_by_text(f"{check_in} — {check_out}").is_visible()
