from __future__ import annotations

from datetime import date, timedelta
from pathlib import Path

from flask import Flask, Response, flash, redirect, render_template, request, url_for

from stayfinder.catalog import HOTELS
from stayfinder.domain import BookingRequest, SearchCriteria
from stayfinder.errors import BookingError
from stayfinder.repository import SQLiteBookingRepository
from stayfinder.service import BookingService


def create_app(
    test_config: dict[str, object] | None = None,
    service: BookingService | None = None,
) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY="local-stayfinder-session",
        DATABASE=str(Path(app.instance_path) / "stayfinder.sqlite3"),
    )
    if test_config:
        app.config.update(test_config)
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    if service is None:
        repository = SQLiteBookingRepository(app.config["DATABASE"])
        repository.initialize()
        service = BookingService(repository)
    app.extensions["booking_service"] = service

    @app.get("/")
    def home() -> str:
        today = date.today()
        check_in_value = request.args.get(
            "check_in", (today + timedelta(days=7)).isoformat()
        )
        check_out_value = request.args.get(
            "check_out", (today + timedelta(days=9)).isoformat()
        )
        city = request.args.get("city", "")
        guests_value = request.args.get("guests", "2")
        try:
            criteria = SearchCriteria(
                city=city or None,
                check_in=date.fromisoformat(check_in_value),
                check_out=date.fromisoformat(check_out_value),
                guests=int(guests_value),
            )
            hotels = service.search(criteria)
        except (BookingError, ValueError):
            hotels = ()
            flash("Проверьте даты и количество гостей.", "error")
        return render_template(
            "index.html",
            hotels=hotels,
            cities=sorted({hotel.city for hotel in HOTELS}),
            selected_city=city,
            check_in=check_in_value,
            check_out=check_out_value,
            guests=guests_value,
        )

    @app.post("/book")
    def book() -> Response:
        try:
            booking = service.book(
                BookingRequest(
                    hotel_id=request.form.get("hotel_id", ""),
                    room_type=request.form.get("room_type", ""),
                    check_in=date.fromisoformat(request.form.get("check_in", "")),
                    check_out=date.fromisoformat(request.form.get("check_out", "")),
                    guests=int(request.form.get("guests", "0")),
                    guest_name=request.form.get("guest_name", ""),
                    email=request.form.get("email", ""),
                )
            )
        except (BookingError, ValueError):
            flash(
                "Не удалось создать бронирование. Проверьте введённые данные.",
                "error",
            )
            return redirect(url_for("home"))
        return redirect(url_for("booking_details", code=booking.code))

    @app.get("/booking/<code>")
    def booking_details(code: str) -> str | tuple[str, int]:
        booking = service.get_booking(code)
        if booking is None:
            return render_template("not_found.html"), 404
        return render_template("confirmation.html", booking=booking)

    return app


__all__ = ["create_app"]
