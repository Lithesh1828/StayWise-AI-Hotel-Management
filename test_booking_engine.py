
from datetime import date, timedelta

from database.booking_service import (
    create_guest,
    create_booking,
    get_available_rooms,
    cancel_booking
)


# Create future test dates

check_in = date.today() + timedelta(days=30)

check_out = check_in + timedelta(days=2)

overlap_check_in = check_in + timedelta(days=1)

overlap_check_out = check_out + timedelta(days=2)

# Convert dates to strings

check_in = check_in.isoformat()
check_out = check_out.isoformat()

overlap_check_in = overlap_check_in.isoformat()
overlap_check_out = overlap_check_out.isoformat()


# STEP 1: Register guest

guest_id = create_guest(
    "Test Guest",
    phone="9876543210"
)

print("Guest registered:", guest_id)


# STEP 2: Check room availability

available = get_available_rooms(
    check_in,
    check_out
)

print("Available rooms:", len(available))

assert any(
    room["room_id"] == 101
    for room in available
)


# STEP 3: Create booking

booking = create_booking(
    guest_id=guest_id,
    room_id=101,
    check_in=check_in,
    check_out=check_out,
    booking_source="Direct Website"
)

print("\nBOOKING CREATED")
print(booking)


# STEP 4: Verify room is no longer available

available_after_booking = get_available_rooms(
    check_in,
    check_out
)

assert not any(
    room["room_id"] == 101
    for room in available_after_booking
)

print("\nRoom 101 is no longer available.")


# STEP 5: Test overlapping booking

guest2 = create_guest(
    "Second Test Guest"
)

try:

    create_booking(
        guest_id=guest2,
        room_id=101,
        check_in=overlap_check_in,
        check_out=overlap_check_out,
        booking_source="Walk-in"
    )

    raise AssertionError(
        "Overlapping booking was incorrectly accepted!"
    )

except ValueError as error:

    print("\nOverlap correctly rejected:", error)


# STEP 6: Cancel original booking

cancel_booking(
    booking["booking_id"]
)

print("\nBooking cancelled successfully.")


# STEP 7: Verify availability restored

available_after_cancel = get_available_rooms(
    check_in,
    check_out
)

assert any(
    room["room_id"] == 101
    for room in available_after_cancel
)

print("Room 101 is available again.")

print("\nALL BOOKING TESTS PASSED!")
