from __future__ import annotations

from datetime import date
from secrets import token_urlsafe

from stayfinder.catalog import HOTELS
from stayfinder.domain import (
    AvailableRoom,
    Booking,
    BookingRequest,
    Hotel,
    HotelAvailability,
    RoomType,
    SearchCriteria,
)
from stayfinder.errors import BookingError
from stayfinder.repository import BookingRepository

MAX_GUESTS = 10
WEEKLY_DISCOUNT = 0.10
LONG_STAY_EXTRA_DISCOUNT = 0.05
DISCOUNT_STRATEGIES = {
    7: WEEKLY_DISCOUNT,
    14: LONG_STAY_EXTRA_DISCOUNT,
}


class BookingService:
    def __init__(
        self,
        repository: BookingRepository,
        hotels: tuple[Hotel, ...] = HOTELS,
    ) -> None:
        self.repository = repository
        self.hotels = hotels

    def search(self, criteria: SearchCriteria) -> tuple[HotelAvailability, ...]:
        self._validate_dates(criteria.check_in, criteria.check_out)
        if not 1 <= criteria.guests <= MAX_GUESTS:
            raise BookingError("Guest count must be between 1 and 10.")

        results = []
        for hotel in self.hotels:
            if criteria.city and hotel.city != criteria.city:
                continue
            available_rooms = []
            for room in hotel.rooms:
                if room.capacity < criteria.guests:
                    continue
                available = self.repository.available_count(
                    hotel.id,
                    room.name,
                    criteria.check_in,
                    criteria.check_out,
                    room.inventory,
                )
                if available > 0:
                    available_rooms.append(AvailableRoom(room, available))
            if available_rooms:
                results.append(HotelAvailability(hotel, tuple(available_rooms)))
        return tuple(results)

    def book(self, request: BookingRequest) -> Booking:
        self._validate_dates(request.check_in, request.check_out)
        name, email = self._validate_guest_details(request)
        hotel, room = self._find_room(request.hotel_id, request.room_type)
        if not 1 <= request.guests <= MAX_GUESTS:
            raise BookingError("Guest count must be between 1 and 10.")
        if request.guests > room.capacity:
            raise BookingError("Guest count exceeds room capacity.")
        if (
            self.repository.available_count(
                hotel.id,
                room.name,
                request.check_in,
                request.check_out,
                room.inventory,
            )
            < 1
        ):
            raise BookingError("No rooms available for these dates.")

        nights = (request.check_out - request.check_in).days
        booking = Booking(
            code=token_urlsafe(6).upper(),
            hotel_id=hotel.id,
            hotel_name=hotel.name,
            room_type=room.name,
            check_in=request.check_in,
            check_out=request.check_out,
            guests=request.guests,
            guest_name=name,
            email=email,
            total=self._calculate_total(room.nightly_rate, nights),
        )
        self.repository.save(booking, room.inventory)
        return booking

    def get_booking(self, code: str) -> Booking | None:
        return self.repository.get(code)

    def _find_hotel(self, hotel_id: str) -> Hotel:
        hotel = next((item for item in self.hotels if item.id == hotel_id), None)
        if hotel is None:
            raise BookingError("The selected hotel does not exist.")
        return hotel

    def _find_room(self, hotel_id: str, room_type: str) -> tuple[Hotel, RoomType]:
        hotel = self._find_hotel(hotel_id)
        room = next((item for item in hotel.rooms if item.name == room_type), None)
        if room is None:
            raise BookingError("The selected room does not exist.")
        return hotel, room

    @staticmethod
    def _validate_guest_details(request: BookingRequest) -> tuple[str, str]:
        name = request.guest_name.strip()
        email = request.email.strip()
        if not name or len(name) > 80 or "@" not in email or len(email) > 120:
            raise BookingError("A valid name and email are required.")
        return name, email

    @staticmethod
    def _calculate_total(nightly_rate: float, nights: int) -> float:
        total = nightly_rate * nights
        for minimum_nights, discount in DISCOUNT_STRATEGIES.items():
            if nights >= minimum_nights:
                total *= 1 - discount
        return round(total, 2)

    @staticmethod
    def _validate_dates(check_in: date, check_out: date) -> None:
        if check_in < date.today() or check_out <= check_in:
            raise BookingError("Choose valid future check-in and check-out dates.")
