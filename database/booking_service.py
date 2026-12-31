
import sqlite3
from datetime import datetime
from pathlib import Path

from database.db_setup import get_connection


# ==========================================
# 1. DATE VALIDATION
# ==========================================

def validate_dates(check_in, check_out):

    try:
        start = datetime.strptime(
            check_in, "%Y-%m-%d"
        ).date()

        end = datetime.strptime(
            check_out, "%Y-%m-%d"
        ).date()

    except ValueError:
        raise ValueError(
            "Dates must use YYYY-MM-DD format."
        )

    if end <= start:
        raise ValueError(
            "Check-out must be after check-in."
        )

    return (end - start).days


# ==========================================
# 2. GET AVAILABLE ROOMS
# ==========================================

def get_available_rooms(check_in, check_out):

    validate_dates(check_in, check_out)

    connection = get_connection()

    query = """
        SELECT
            r.room_id,
            r.room_type,
            r.price_per_night

        FROM rooms r

        WHERE r.status != 'Maintenance'

        AND NOT EXISTS (

            SELECT 1

            FROM bookings b

            WHERE b.room_id = r.room_id

            AND b.status IN (
                'Pending',
                'Confirmed',
                'Checked-in'
            )

            AND ? < b.check_out_date

            AND ? > b.check_in_date

        )

        ORDER BY r.room_id
    """

    try:

        rooms = connection.execute(
            query,
            (check_in, check_out)
        ).fetchall()

        return [
            dict(room)
            for room in rooms
        ]

    finally:
        connection.close()


# ==========================================
# 3. REGISTER A GUEST
# ==========================================

def create_guest(full_name, email=None, phone=None):

    if not full_name or not full_name.strip():
        raise ValueError("Guest name is required.")

    connection = get_connection()

    try:

        cursor = connection.execute(
            """
            INSERT INTO guests
            (full_name, email, phone)

            VALUES (?, ?, ?)
            """,
            (
                full_name.strip(),
                email.strip() if email else None,
                phone.strip() if phone else None
            )
        )

        connection.commit()

        return cursor.lastrowid

    except sqlite3.IntegrityError as error:

        connection.rollback()

        if "guests.email" in str(error):
            raise ValueError(
                "A guest with this email already exists."
            ) from error

        raise ValueError(
            "Unable to register guest."
        ) from error

    finally:
        connection.close()


# ==========================================
# 4. CREATE A HOTEL BOOKING
# ==========================================

def create_booking(
    guest_id,
    room_id,
    check_in,
    check_out,
    booking_source
):

    nights = validate_dates(
        check_in,
        check_out
    )

    allowed_sources = [
        "Direct Website",
        "Booking.com",
        "MakeMyTrip",
        "Walk-in",
        "Phone"
    ]

    if booking_source not in allowed_sources:
        raise ValueError("Invalid booking source.")

    connection = get_connection()

    try:

        # Start a write transaction.
        # This prevents competing booking operations
        # from simultaneously passing availability checks.

        connection.execute("BEGIN IMMEDIATE")

        # Check whether the guest exists.

        guest = connection.execute(
            """
            SELECT guest_id
            FROM guests
            WHERE guest_id = ?
            """,
            (guest_id,)
        ).fetchone()

        if guest is None:
            raise ValueError("Guest does not exist.")

        # Check room and obtain its price.

        room = connection.execute(
            """
            SELECT
                room_id,
                price_per_night,
                status

            FROM rooms

            WHERE room_id = ?
            """,
            (room_id,)
        ).fetchone()

        if room is None:
            raise ValueError("Room does not exist.")

        if room["status"] == "Maintenance":
            raise ValueError(
                "This room is under maintenance."
            )

        # Check overlapping bookings.

        conflict = connection.execute(
            """
            SELECT booking_id

            FROM bookings

            WHERE room_id = ?

            AND status IN (
                'Pending',
                'Confirmed',
                'Checked-in'
            )

            AND ? < check_out_date

            AND ? > check_in_date

            LIMIT 1
            """,
            (room_id, check_in, check_out)
        ).fetchone()

        if conflict:
            raise ValueError(
                "This room is already booked for these dates."
            )

        # Calculate booking amount.

        price = room["price_per_night"]

        total_amount = nights * price

        # Insert booking.

        cursor = connection.execute(
            """
            INSERT INTO bookings (

                guest_id,
                room_id,
                check_in_date,
                check_out_date,
                booking_source,
                status,
                total_amount

            )

            VALUES (?, ?, ?, ?, ?, 'Confirmed', ?)
            """,
            (
                guest_id,
                room_id,
                check_in,
                check_out,
                booking_source,
                total_amount
            )
        )

        booking_id = cursor.lastrowid

        connection.commit()

        return {
            "booking_id": booking_id,
            "nights": nights,
            "price_per_night": price,
            "total_amount": total_amount
        }

    except Exception:

        connection.rollback()

        raise

    finally:
        connection.close()


# ==========================================
# 5. GET ALL BOOKINGS
# ==========================================

def get_all_bookings():

    connection = get_connection()

    query = """
        SELECT

            b.booking_id,

            g.full_name AS guest_name,

            r.room_id,

            r.room_type,

            b.check_in_date,

            b.check_out_date,

            b.booking_source,

            b.status,

            b.total_amount

        FROM bookings b

        JOIN guests g
            ON b.guest_id = g.guest_id

        JOIN rooms r
            ON b.room_id = r.room_id

        ORDER BY b.created_at DESC
    """

    try:

        rows = connection.execute(query).fetchall()

        return [
            dict(row)
            for row in rows
        ]

    finally:
        connection.close()


# ==========================================
# 6. CANCEL A BOOKING
# ==========================================

def cancel_booking(booking_id):

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        result = connection.execute(
            """
            UPDATE bookings

            SET status = 'Cancelled'

            WHERE booking_id = ?

            AND status IN ('Pending', 'Confirmed')
            """,
            (booking_id,)
        )

        if result.rowcount == 0:

            raise ValueError(
                "Booking not found or cannot be cancelled."
            )

        connection.commit()

        return True

    except Exception:

        connection.rollback()

        raise

    finally:
        connection.close()
