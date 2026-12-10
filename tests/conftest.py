from __future__ import annotations

from datetime import date, timedelta

import pytest

from stayfinder import create_app
from stayfinder.repository import SQLiteBookingRepository
from stayfinder.service import BookingService


@pytest.fixture
def booking_service(tmp_path):
    repository = SQLiteBookingRepository(tmp_path / "bookings.sqlite3")
    repository.initialize()
    return BookingService(repository)


@pytest.fixture
def app(tmp_path):
    return create_app(
        {
            "TESTING": True,
            "DATABASE": str(tmp_path / "web-bookings.sqlite3"),
        }
    )


@pytest.fixture
def future_dates():
    check_in = date.today() + timedelta(days=30)
    return check_in, check_in + timedelta(days=2)
