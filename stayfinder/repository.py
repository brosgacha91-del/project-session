from __future__ import annotations

import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
from typing import Protocol

from stayfinder.domain import Booking
from stayfinder.errors import SoldOutError


class BookingRepository(Protocol):
    def available_count(
        self, hotel_id: str, room_type: str, check_in: date, check_out: date, inventory: int
    ) -> int: ...

    def save(self, booking: Booking, inventory: int) -> None: ...

    def get(self, code: str) -> Booking | None: ...


class SQLiteBookingRepository:
    def __init__(self, database_path: str | Path) -> None:
        self.database_path = str(database_path)

    def initialize(self) -> None:
        Path(self.database_path).parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS bookings (
                        code TEXT PRIMARY KEY,
                        hotel_id TEXT NOT NULL,
                        hotel_name TEXT NOT NULL,
                        room_type TEXT NOT NULL,
                        check_in TEXT NOT NULL,
                        check_out TEXT NOT NULL,
                        guests INTEGER NOT NULL,
                        guest_name TEXT NOT NULL,
                        email TEXT NOT NULL,
                        total REAL NOT NULL
                    )"""
                )

    def available_count(
        self,
        hotel_id: str,
        room_type: str,
        check_in: date,
        check_out: date,
        inventory: int,
    ) -> int:
        with closing(sqlite3.connect(self.database_path)) as connection:
            booked = connection.execute(
                """SELECT COUNT(*) FROM bookings
                WHERE hotel_id = ? AND room_type = ?
                AND check_in < ? AND check_out > ?""",
                (hotel_id, room_type, check_out.isoformat(), check_in.isoformat()),
            ).fetchone()[0]
        return inventory - booked

    def save(self, booking: Booking, inventory: int) -> None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            with connection:
                connection.execute("BEGIN IMMEDIATE")
                booked = connection.execute(
                    """SELECT COUNT(*) FROM bookings
                    WHERE hotel_id = ? AND room_type = ?
                    AND check_in < ? AND check_out > ?""",
                    (
                        booking.hotel_id,
                        booking.room_type,
                        booking.check_out.isoformat(),
                        booking.check_in.isoformat(),
                    ),
                ).fetchone()[0]
                if booked >= inventory:
                    raise SoldOutError("No rooms available for these dates.")
                connection.execute(
                    """INSERT INTO bookings
                    (code, hotel_id, hotel_name, room_type, check_in, check_out,
                     guests, guest_name, email, total)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (
                        booking.code,
                        booking.hotel_id,
                        booking.hotel_name,
                        booking.room_type,
                        booking.check_in.isoformat(),
                        booking.check_out.isoformat(),
                        booking.guests,
                        booking.guest_name,
                        booking.email,
                        booking.total,
                    ),
                )

    def get(self, code: str) -> Booking | None:
        with closing(sqlite3.connect(self.database_path)) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                "SELECT * FROM bookings WHERE code = ?", (code,)
            ).fetchone()
        if row is None:
            return None
        return Booking(
            code=row["code"],
            hotel_id=row["hotel_id"],
            hotel_name=row["hotel_name"],
            room_type=row["room_type"],
            check_in=date.fromisoformat(row["check_in"]),
            check_out=date.fromisoformat(row["check_out"]),
            guests=row["guests"],
            guest_name=row["guest_name"],
            email=row["email"],
            total=row["total"],
        )
