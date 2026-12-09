"""In-memory seat reservations for a single theatre showing."""


class TheatreSystem:
    """Track availability for rows A through D, with five seats per row."""

    def __init__(self):
        self._availability: dict[str, bool] = {}
        for row in "ABCD":
            for column in range(1, 6):
                self._availability[f"{row}{column}"] = True

    def is_available(self, seat_id: str) -> bool:
        if seat_id not in self._availability:
            raise ValueError(f"Unknown seat: {seat_id}")
        return self._availability[seat_id]

    def get_available_seats(self) -> list[str]:
        """Return available identifiers in row and seat-number order."""
        return [seat for seat, available in self._availability.items() if available]

    def mark_available(self, seat_id: str) -> None:
        if self.is_available(seat_id):
            raise ValueError(f"Seat {seat_id} is already available")
        self._availability[seat_id] = True

    def mark_reserved(self, seat_id: str) -> None:
        if not self.is_available(seat_id):
            raise ValueError(f"Seat {seat_id} is already reserved")
        self._availability[seat_id] = False


class SeatReservationSystem:
    """Manage one theatre's bookings, using customer names as identifiers."""

    def __init__(self):
        self._theatre = TheatreSystem()
        self._reservations: dict[str, set[str]] = {}

    def reserve_seat(self, customer_name: str, seat_id: str) -> None:
        self._theatre.mark_reserved(seat_id)
        self._reservations.setdefault(customer_name, set()).add(seat_id)

    def retrieve_all_seats(self) -> dict[str, set[str]]:
        """Return a snapshot of reserved seat identifiers grouped by customer."""
        return {name: seats.copy() for name, seats in self._reservations.items()}

    def cancel_seat(self, customer_name: str, seat_id: str) -> str:
        if self._theatre.is_available(seat_id):
            raise ValueError(f"Seat {seat_id} has no reservation")
        seats = self._reservations.get(customer_name)
        if seats is None or seat_id not in seats:
            raise ValueError(f"Seat {seat_id} is reserved by another customer")

        self._theatre.mark_available(seat_id)
        seats.remove(seat_id)
        if not seats:
            del self._reservations[customer_name]
        return seat_id
