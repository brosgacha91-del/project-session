from __future__ import annotations

from dataclasses import replace
from datetime import timedelta

import pytest

from stayfinder.catalog import HOTELS
from stayfinder.domain import BookingRequest, Hotel, RoomType, SearchCriteria
from stayfinder.errors import BookingError
from stayfinder.repository import SQLiteBookingRepository
from stayfinder.service import BookingService


def make_request(hotel_id, room_type, check_in, check_out, **overrides):
    values = {
        "hotel_id": hotel_id,
        "room_type": room_type,
        "check_in": check_in,
        "check_out": check_out,
        "guests": 2,
        "guest_name": "  Alex Guest  ",
        "email": "alex@example.com",
    }
    values.update(overrides)
    return BookingRequest(**values)


def test_search_returns_hotels_and_available_rooms(booking_service, future_dates):
    check_in, check_out = future_dates

    results = booking_service.search(SearchCriteria(None, check_in, check_out, 2))

    assert {result.hotel.city for result in results} == {"Helsinki", "Tampere", "Turku"}
    assert all(result.rooms for result in results)


def test_search_filters_by_city_and_guest_capacity(booking_service, future_dates):
    check_in, check_out = future_dates

    results = booking_service.search(SearchCriteria("Helsinki", check_in, check_out, 4))

    assert len(results) == 1
    assert results[0].hotel.city == "Helsinki"
    assert [available.room.name for available in results[0].rooms] == ["Family"]


@pytest.mark.parametrize("guests", [0, 11])
def test_search_rejects_guest_counts_outside_supported_range(
    booking_service, future_dates, guests
):
    check_in, check_out = future_dates

    with pytest.raises(BookingError, match="Guest count"):
        booking_service.search(SearchCriteria(None, check_in, check_out, guests))


def test_search_rejects_checkout_before_checkin(booking_service, future_dates):
    check_in, _ = future_dates

    with pytest.raises(BookingError, match="future"):
        booking_service.search(
            SearchCriteria(None, check_in, check_in, guests=2)
        )


@pytest.mark.parametrize(
    ("nights", "expected_total"),
    [(2, 184.0), (7, 579.6), (14, 1101.24)],
)
def test_booking_prices_short_weekly_and_long_stays(
    booking_service, future_dates, nights, expected_total
):
    check_in, _ = future_dates
    check_out = check_in + timedelta(days=nights)

    booking = booking_service.book(
        make_request("aurora", "Standard", check_in, check_out)
    )

    assert booking.total == expected_total


def test_booking_persists_confirmation_and_normalizes_guest_name(
    booking_service, future_dates
):
    check_in, check_out = future_dates

    created = booking_service.book(
        make_request("aurora", "Standard", check_in, check_out)
    )
    loaded = booking_service.get_booking(created.code)

    assert loaded == created
    assert loaded is not None
    assert loaded.guest_name == "Alex Guest"


def test_booking_rejects_guest_count_above_room_capacity(
    booking_service, future_dates
):
    check_in, check_out = future_dates

    with pytest.raises(BookingError, match="capacity"):
        booking_service.book(
            make_request(
                "aurora", "Standard", check_in, check_out, guests=3
            )
        )


def test_booking_rejects_invalid_email(booking_service, future_dates):
    check_in, check_out = future_dates

    with pytest.raises(BookingError, match="name and email"):
        booking_service.book(
            make_request(
                "aurora",
                "Standard",
                check_in,
                check_out,
                email="not-an-email",
            )
        )


def test_booking_prevents_overbooking_but_allows_adjacent_dates(tmp_path, future_dates):
    check_in, check_out = future_dates
    hotel = replace(
        HOTELS[0],
        rooms=(RoomType("Standard", 100, capacity=2, inventory=1),),
    )
    repository = SQLiteBookingRepository(tmp_path / "single-room.sqlite3")
    repository.initialize()
    service = BookingService(repository, hotels=(hotel,))
    service.book(make_request(hotel.id, "Standard", check_in, check_out))

    with pytest.raises(BookingError, match="No rooms"):
        service.book(make_request(hotel.id, "Standard", check_in, check_out))

    adjacent_booking = service.book(
        make_request(
            hotel.id, "Standard", check_out, check_out + timedelta(days=1)
        )
    )
    assert adjacent_booking.check_in == check_out
