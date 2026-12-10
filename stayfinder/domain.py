from __future__ import annotations

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True, slots=True)
class RoomType:
    name: str
    nightly_rate: float
    capacity: int
    inventory: int


@dataclass(frozen=True, slots=True)
class Hotel:
    id: str
    name: str
    city: str
    rating: float
    rooms: tuple[RoomType, ...]


@dataclass(frozen=True, slots=True)
class SearchCriteria:
    city: str | None
    check_in: date
    check_out: date
    guests: int


@dataclass(frozen=True, slots=True)
class BookingRequest:
    hotel_id: str
    room_type: str
    check_in: date
    check_out: date
    guests: int
    guest_name: str
    email: str


@dataclass(frozen=True, slots=True)
class AvailableRoom:
    room: RoomType
    available: int


@dataclass(frozen=True, slots=True)
class HotelAvailability:
    hotel: Hotel
    rooms: tuple[AvailableRoom, ...]


@dataclass(frozen=True, slots=True)
class Booking:
    code: str
    hotel_id: str
    hotel_name: str
    room_type: str
    check_in: date
    check_out: date
    guests: int
    guest_name: str
    email: str
    total: float
