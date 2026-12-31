
import sqlite3
import pandas as pd
from pathlib import Path

# ----------------------------------
# PROJECT PATHS
# ----------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

DATA_FILE = BASE_DIR / "data" / "rooms.csv"
DB_FILE = BASE_DIR / "database" / "hotel.db"


# ----------------------------------
# DATABASE CONNECTION
# ----------------------------------

def get_connection():

    connection = sqlite3.connect(
        DB_FILE,
        timeout=30
        )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
        )

    return connection


# ----------------------------------
# CREATE DATABASE TABLES
# ----------------------------------

def create_tables():

    connection = get_connection()

    cursor = connection.cursor()

    # ROOMS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS rooms (

            room_id INTEGER PRIMARY KEY,

            room_type TEXT NOT NULL
                CHECK(room_type IN (
                    'Standard', 'Deluxe', 'Suite'
                )),

            price_per_night REAL NOT NULL
                CHECK(price_per_night > 0),

            status TEXT NOT NULL DEFAULT 'Available'
                CHECK(status IN (
                    'Available',
                    'Occupied',
                    'Maintenance'
                ))
        )
    """)

    # GUESTS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS guests (

            guest_id INTEGER PRIMARY KEY AUTOINCREMENT,

            full_name TEXT NOT NULL,

            email TEXT UNIQUE,

            phone TEXT,

            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # BOOKINGS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (

            booking_id INTEGER PRIMARY KEY AUTOINCREMENT,

            guest_id INTEGER NOT NULL,

            room_id INTEGER NOT NULL,

            check_in_date TEXT NOT NULL,

            check_out_date TEXT NOT NULL,

            booking_source TEXT NOT NULL,

            status TEXT NOT NULL DEFAULT 'Confirmed',

            total_amount REAL NOT NULL
                CHECK(total_amount >= 0),

            created_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(guest_id)
                REFERENCES guests(guest_id),

            FOREIGN KEY(room_id)
                REFERENCES rooms(room_id),

            CHECK(check_out_date > check_in_date),

            CHECK(status IN (
                'Pending',
                'Confirmed',
                'Checked-in',
                'Checked-out',
                'Cancelled'
            ))
        )
    """)

    # PAYMENTS TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS payments (

            payment_id INTEGER PRIMARY KEY AUTOINCREMENT,

            booking_id INTEGER NOT NULL,

            amount REAL NOT NULL CHECK(amount > 0),

            payment_method TEXT NOT NULL,

            payment_status TEXT NOT NULL DEFAULT 'Pending',

            paid_at TEXT DEFAULT CURRENT_TIMESTAMP,

            FOREIGN KEY(booking_id)
                REFERENCES bookings(booking_id),

            CHECK(payment_status IN (
                'Pending',
                'Completed',
                'Refunded',
                'Failed'
            ))
        )
    """)

    # HOUSEKEEPING TABLE

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS housekeeping (

            task_id INTEGER PRIMARY KEY AUTOINCREMENT,

            room_id INTEGER NOT NULL,

            task_date TEXT NOT NULL,

            task_status TEXT NOT NULL DEFAULT 'Pending',

            assigned_to TEXT,

            notes TEXT,

            FOREIGN KEY(room_id)
                REFERENCES rooms(room_id),

            CHECK(task_status IN (
                'Pending',
                'In Progress',
                'Completed'
            ))
        )
    """)

    # INDEXES FOR FASTER DATABASE QUERIES

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_booking_room_dates
        ON bookings(room_id, check_in_date, check_out_date)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_booking_guest
        ON bookings(guest_id)
    """)

    # PREVENT OVERLAPPING ACTIVE BOOKINGS

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS prevent_booking_overlap

        BEFORE INSERT ON bookings

        WHEN NEW.status IN (
            'Pending', 'Confirmed', 'Checked-in'
        )

        BEGIN

            SELECT RAISE(ABORT, 'Room already booked for these dates')

            WHERE EXISTS (

                SELECT 1
                FROM bookings

                WHERE room_id = NEW.room_id

                AND status IN (
                    'Pending', 'Confirmed', 'Checked-in'
                )

                AND NEW.check_in_date < check_out_date

                AND NEW.check_out_date > check_in_date

            );

        END;
    """)

    # SAME VALIDATION WHEN AN EXISTING BOOKING IS UPDATED

    cursor.execute("""
        CREATE TRIGGER IF NOT EXISTS prevent_booking_overlap_update

        BEFORE UPDATE OF room_id, check_in_date, check_out_date, status
        ON bookings

        WHEN NEW.status IN (
            'Pending', 'Confirmed', 'Checked-in'
        )

        BEGIN

            SELECT RAISE(ABORT, 'Room already booked for these dates')

            WHERE EXISTS (

                SELECT 1
                FROM bookings

                WHERE room_id = NEW.room_id

                AND booking_id != NEW.booking_id

                AND status IN (
                    'Pending', 'Confirmed', 'Checked-in'
                )

                AND NEW.check_in_date < check_out_date

                AND NEW.check_out_date > check_in_date

            );

        END;
    """)

    connection.commit()

    connection.close()

    print("Database tables created successfully!")


# ----------------------------------
# IMPORT ROOM DATA FROM CSV
# ----------------------------------

def import_rooms():

    if not DATA_FILE.exists():

        raise FileNotFoundError(
            f"Room dataset not found: {DATA_FILE}"
        )

    df = pd.read_csv(DATA_FILE)

    required_columns = [
        "room_id",
        "room_type",
        "price_per_night",
        "status"
    ]

    if not all(column in df.columns for column in required_columns):

        raise ValueError("Room dataset has missing columns.")

    if df["room_id"].isnull().any() or df["room_id"].duplicated().any():

        raise ValueError("Room IDs must be present and unique.")

    if (df["price_per_night"] <= 0).any():

        raise ValueError("Room prices must be positive.")

    if not df["room_type"].isin(
        ["Standard", "Deluxe", "Suite"]
    ).all():

        raise ValueError("Invalid room type found.")

    if not df["status"].isin(
        ["Available", "Occupied", "Maintenance"]
    ).all():

        raise ValueError("Invalid room status found.")

    connection = get_connection()

    cursor = connection.cursor()

    cursor.executemany("""
    INSERT OR IGNORE INTO rooms
    (room_id, room_type, price_per_night, status)
    VALUES (?, ?, ?, ?)
    """, df[required_columns].itertuples(
    index=False, name=None
    ))

    connection.commit()


# ----------------------------------
# VERIFY DATABASE
# ----------------------------------

def verify_database():

    connection = get_connection()

    query = """
        SELECT
            room_type,
            COUNT(*) AS total_rooms,
            AVG(price_per_night) AS average_price

        FROM rooms

        GROUP BY room_type
    """

    result = pd.read_sql_query(query, connection)

    print("\nROOM INVENTORY SUMMARY")

    print(result.to_string(index=False))

    print("\nTOTAL ROOMS:",
          pd.read_sql_query(
              "SELECT COUNT(*) AS total FROM rooms",
              connection
          ).iloc[0, 0])

    connection.close()


# ----------------------------------
# MAIN EXECUTION
# ----------------------------------

if __name__ == "__main__":

    create_tables()

    import_rooms()

    verify_database()
    
    
