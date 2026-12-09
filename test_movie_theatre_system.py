import pytest

from movie_theatre_booking_system import SeatReservationSystem, TheatreSystem


def test_new_theatre_has_twenty_available_seats():
    # Arrange
    theatre = TheatreSystem()
    expected = [f"{row}{number}" for row in "ABCD" for number in range(1, 6)]

    # Act
    available = theatre.get_available_seats()

    # Assert
    assert available == expected
    assert all(theatre.is_available(seat) for seat in available)


def test_reserved_seat_is_unavailable():
    theatre = TheatreSystem()

    theatre.mark_reserved("B3")

    assert theatre.is_available("B3") is False
    assert "B3" not in theatre.get_available_seats()


@pytest.mark.parametrize("customer", ["Lee", "Sam"])
def test_duplicate_reservation_preserves_original_booking(customer):
    bookings = SeatReservationSystem()
    bookings.reserve_seat("Lee", "A1")

    with pytest.raises(ValueError, match="already reserved"):
        bookings.reserve_seat(customer, "A1")

    assert bookings.retrieve_all_seats() == {"Lee": {"A1"}}


def test_unknown_seat_cannot_be_reserved():
    bookings = SeatReservationSystem()

    with pytest.raises(ValueError, match="Unknown seat: A6"):
        bookings.reserve_seat("Lee", "A6")

    assert bookings.retrieve_all_seats() == {}


def test_cancelling_an_unreserved_seat_raises():
    bookings = SeatReservationSystem()

    with pytest.raises(ValueError, match="has no reservation"):
        bookings.cancel_seat("Lee", "A1")

    assert bookings.retrieve_all_seats() == {}


def test_only_the_customer_who_reserved_a_seat_can_cancel_it():
    bookings = SeatReservationSystem()
    bookings.reserve_seat("Lee", "B2")

    with pytest.raises(ValueError, match="another customer"):
        bookings.cancel_seat("Sam", "B2")

    assert bookings.retrieve_all_seats() == {"Lee": {"B2"}}


def test_customer_can_release_one_seat_for_another_customer():
    bookings = SeatReservationSystem()
    bookings.reserve_seat("Lee", "A1")
    bookings.reserve_seat("Lee", "A2")

    released = bookings.cancel_seat("Lee", "A1")
    bookings.reserve_seat("Sam", "A1")

    assert released == "A1"
    assert bookings.retrieve_all_seats() == {"Lee": {"A2"}, "Sam": {"A1"}}


def test_full_theatre_has_no_available_seats():
    theatre = TheatreSystem()
    for seat in theatre.get_available_seats():
        theatre.mark_reserved(seat)

    available = theatre.get_available_seats()

    assert available == []
