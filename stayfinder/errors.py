class BookingError(Exception):
    """Expected invalid booking or search request."""


class SoldOutError(BookingError):
    """No rooms remain for the requested period."""
