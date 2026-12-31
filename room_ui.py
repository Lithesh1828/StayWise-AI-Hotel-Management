
import streamlit as st
import pandas as pd
import plotly.express as px
import sqlite3

from datetime import date, datetime
from database.db_setup import get_connection


# ============================================================
# 1. PROFESSIONAL THEME
# ============================================================

def apply_room_theme():
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #F0F7FF 0%, #F8FAFF 55%, #F0FDFA 100%);
    }

    .room-title {
        color: #2563EB;
        font-size: 34px;
        font-weight: 800;
        margin-bottom: 4px;
    }

    .room-subtitle {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 24px;
    }

    .room-section {
        color: #0F766E;
        font-size: 21px;
        font-weight: 750;
        margin-top: 12px;
        margin-bottom: 12px;
    }

    .room-card {
        background: #FFFFFF;
        border: 1px solid #D8E7FA;
        border-radius: 14px;
        padding: 18px;
        min-height: 112px;
        box-shadow: 0 3px 12px rgba(37, 99, 235, 0.05);
    }

    .room-card-label {
        color: #64748B;
        font-size: 13px;
        font-weight: 600;
    }

    .room-card-value {
        color: #1D4ED8;
        font-size: 28px;
        font-weight: 800;
        margin-top: 8px;
    }

    .room-card-note {
        color: #64748B;
        font-size: 12px;
        margin-top: 3px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        background: linear-gradient(90deg, #0D9488, #2563EB);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 650;
    }

    div.stButton > button:hover,
    div.stDownloadButton > button:hover {
        color: white;
        border: 1px solid #0D9488;
    }

    h2, h3 {
        color: #0F766E;
    }
    </style>
    """, unsafe_allow_html=True)


# ============================================================
# 2. SAFE DATABASE CONNECTION AND SCHEMA EXTENSION
# ============================================================

def ensure_room_operations_schema():
    """
    Add a separate maintenance table without modifying or deleting
    existing hotel tables. Safe to run repeatedly.
    """
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_requests (
                request_id INTEGER PRIMARY KEY AUTOINCREMENT,
                room_id INTEGER NOT NULL,
                issue TEXT NOT NULL,
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK(priority IN ('Low', 'Medium', 'High', 'Urgent')),
                request_status TEXT NOT NULL DEFAULT 'Open'
                    CHECK(request_status IN ('Open', 'In Progress', 'Resolved')),
                reported_by TEXT,
                reported_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                resolved_at TEXT,
                resolution_notes TEXT,
                FOREIGN KEY(room_id) REFERENCES rooms(room_id)
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_maintenance_room
            ON maintenance_requests(room_id)
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_maintenance_status
            ON maintenance_requests(request_status)
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


# ============================================================
# 3. DATA LOADING
# ============================================================

def load_room_data():
    connection = get_connection()

    try:
        query = """
            SELECT
                r.room_id,
                r.room_type,
                r.price_per_night,
                r.status,
                CASE
                    WHEN EXISTS (
                        SELECT 1
                        FROM bookings b
                        WHERE b.room_id = r.room_id
                        AND b.status = 'Checked-in'
                    )
                    THEN 'Currently Checked-in'
                    ELSE 'Not Checked-in'
                END AS occupancy_state
            FROM rooms r
            ORDER BY r.room_id
        """

        return pd.read_sql_query(query, connection)

    finally:
        connection.close()


def load_housekeeping_data():
    connection = get_connection()

    try:
        query = """
            SELECT
                h.task_id,
                h.room_id,
                r.room_type,
                h.task_date,
                h.task_status,
                h.assigned_to,
                h.notes
            FROM housekeeping h
            LEFT JOIN rooms r ON h.room_id = r.room_id
            ORDER BY h.task_date DESC, h.task_id DESC
        """

        return pd.read_sql_query(query, connection)

    finally:
        connection.close()


def load_maintenance_data():
    connection = get_connection()

    try:
        query = """
            SELECT
                m.request_id,
                m.room_id,
                r.room_type,
                m.issue,
                m.priority,
                m.request_status,
                m.reported_by,
                m.reported_at,
                m.resolved_at,
                m.resolution_notes
            FROM maintenance_requests m
            LEFT JOIN rooms r ON m.room_id = r.room_id
            ORDER BY
                CASE m.priority
                    WHEN 'Urgent' THEN 1
                    WHEN 'High' THEN 2
                    WHEN 'Medium' THEN 3
                    ELSE 4
                END,
                m.reported_at DESC
        """

        return pd.read_sql_query(query, connection)

    finally:
        connection.close()


def load_room_performance():
    connection = get_connection()

    try:
        query = """
            SELECT
                r.room_type,
                COUNT(DISTINCT r.room_id) AS total_rooms,
                COUNT(b.booking_id) AS total_bookings,
                COALESCE(SUM(
                    CASE
                        WHEN b.status != 'Cancelled'
                        THEN b.total_amount
                        ELSE 0
                    END
                ), 0) AS booking_value
            FROM rooms r
            LEFT JOIN bookings b ON r.room_id = b.room_id
            GROUP BY r.room_type
            ORDER BY booking_value DESC
        """

        return pd.read_sql_query(query, connection)

    finally:
        connection.close()


# ============================================================
# 4. ROOM OPERATIONS
# ============================================================

def update_room_details(room_id, price, status):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        checked_in = connection.execute("""
            SELECT COUNT(*)
            FROM bookings
            WHERE room_id = ?
            AND status = 'Checked-in'
        """, (room_id,)).fetchone()[0]

        if checked_in and status != "Occupied":
            raise ValueError(
                "This room has a checked-in guest. "
                "Its status cannot be changed away from Occupied."
            )

        if status == "Occupied" and not checked_in:
            raise ValueError(
                "A room can only be marked Occupied when a guest "
                "has an active check-in."
            )

        connection.execute("""
            UPDATE rooms
            SET price_per_night = ?,
                status = ?
            WHERE room_id = ?
        """, (price, status, room_id))

        connection.commit()
        return True, "Room details updated successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# ============================================================
# 5. HOUSEKEEPING OPERATIONS
# ============================================================

def create_housekeeping_task(
    room_id, task_date, assigned_to, notes
):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        room = connection.execute("""
            SELECT status
            FROM rooms
            WHERE room_id = ?
        """, (room_id,)).fetchone()

        if room is None:
            raise ValueError("Selected room does not exist.")

        connection.execute("""
            INSERT INTO housekeeping (
                room_id,
                task_date,
                task_status,
                assigned_to,
                notes
            )
            VALUES (?, ?, 'Pending', ?, ?)
        """, (
            room_id,
            task_date.isoformat(),
            assigned_to.strip(),
            notes.strip()
        ))

        connection.commit()
        return True, "Housekeeping task created successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def update_housekeeping_task(task_id, new_status):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        task = connection.execute("""
            SELECT room_id
            FROM housekeeping
            WHERE task_id = ?
        """, (task_id,)).fetchone()

        if task is None:
            raise ValueError("Housekeeping task not found.")

        connection.execute("""
            UPDATE housekeeping
            SET task_status = ?
            WHERE task_id = ?
        """, (new_status, task_id))

        # When cleaning is completed, mark the room Available
        # only if no guest is currently checked in and no
        # unresolved maintenance request exists.
        if new_status == "Completed":
            checked_in = connection.execute("""
                SELECT COUNT(*)
                FROM bookings
                WHERE room_id = ?
                AND status = 'Checked-in'
            """, (task["room_id"],)).fetchone()[0]

            open_maintenance = connection.execute("""
                SELECT COUNT(*)
                FROM maintenance_requests
                WHERE room_id = ?
                AND request_status != 'Resolved'
            """, (task["room_id"],)).fetchone()[0]

            if not checked_in and not open_maintenance:
                connection.execute("""
                    UPDATE rooms
                    SET status = 'Available'
                    WHERE room_id = ?
                    AND status != 'Maintenance'
                """, (task["room_id"],))

        connection.commit()
        return True, "Housekeeping task updated successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# ============================================================
# 6. MAINTENANCE OPERATIONS
# ============================================================

def create_maintenance_request(
    room_id, issue, priority, reported_by
):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        room = connection.execute("""
            SELECT room_id
            FROM rooms
            WHERE room_id = ?
        """, (room_id,)).fetchone()

        if room is None:
            raise ValueError("Selected room does not exist.")

        checked_in = connection.execute("""
            SELECT COUNT(*)
            FROM bookings
            WHERE room_id = ?
            AND status = 'Checked-in'
        """, (room_id,)).fetchone()[0]

        if checked_in:
            raise ValueError(
                "This room currently has a checked-in guest. "
                "Handle the guest relocation/check-out before "
                "placing it under maintenance."
            )

        connection.execute("""
            INSERT INTO maintenance_requests (
                room_id,
                issue,
                priority,
                request_status,
                reported_by
            )
            VALUES (?, ?, ?, 'Open', ?)
        """, (
            room_id,
            issue.strip(),
            priority,
            reported_by.strip()
        ))

        connection.execute("""
            UPDATE rooms
            SET status = 'Maintenance'
            WHERE room_id = ?
        """, (room_id,))

        connection.commit()
        return True, "Maintenance request created. Room blocked."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def update_maintenance_request(
    request_id, new_status, resolution_notes=""
):
    connection = get_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        request = connection.execute("""
            SELECT room_id
            FROM maintenance_requests
            WHERE request_id = ?
        """, (request_id,)).fetchone()

        if request is None:
            raise ValueError("Maintenance request not found.")

        if new_status == "Resolved":
            connection.execute("""
                UPDATE maintenance_requests
                SET request_status = ?,
                    resolved_at = CURRENT_TIMESTAMP,
                    resolution_notes = ?
                WHERE request_id = ?
            """, (
                new_status,
                resolution_notes.strip(),
                request_id
            ))

            room_id = request["room_id"]

            remaining = connection.execute("""
                SELECT COUNT(*)
                FROM maintenance_requests
                WHERE room_id = ?
                AND request_status != 'Resolved'
                AND request_id != ?
            """, (room_id, request_id)).fetchone()[0]

            checked_in = connection.execute("""
                SELECT COUNT(*)
                FROM bookings
                WHERE room_id = ?
                AND status = 'Checked-in'
            """, (room_id,)).fetchone()[0]

            if not remaining and not checked_in:
                connection.execute("""
                    UPDATE rooms
                    SET status = 'Available'
                    WHERE room_id = ?
                """, (room_id,))

        else:
            connection.execute("""
                UPDATE maintenance_requests
                SET request_status = ?
                WHERE request_id = ?
            """, (new_status, request_id))

        connection.commit()
        return True, "Maintenance request updated successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# ============================================================
# 7. KPI CARD
# ============================================================

def room_metric(label, value, note):
    st.markdown(f"""
        <div class="room-card">
            <div class="room-card-label">{label}</div>
            <div class="room-card-value">{value}</div>
            <div class="room-card-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


# ============================================================
# 8. ROOM OVERVIEW
# ============================================================

def render_room_overview(rooms, housekeeping, maintenance):
    st.markdown('<div class="room-section">Room Operations Overview</div>',
                unsafe_allow_html=True)

    total_rooms = len(rooms)
    available = int((rooms["status"] == "Available").sum())
    occupied = int((rooms["status"] == "Occupied").sum())
    maintenance_count = int(
        (rooms["status"] == "Maintenance").sum()
    )

    pending_tasks = 0
    if not housekeeping.empty:
        pending_tasks = int(
            (housekeeping["task_status"] != "Completed").sum()
        )

    open_requests = 0
    if not maintenance.empty:
        open_requests = int(
            (maintenance["request_status"] != "Resolved").sum()
        )

    occupancy_rate = (
        occupied / total_rooms * 100 if total_rooms else 0
    )

    c1, c2, c3 = st.columns(3)

    with c1:
        room_metric("Total Rooms", total_rooms, "Registered inventory")

    with c2:
        room_metric("Available Rooms", available, "Ready according to room status")

    with c3:
        room_metric("Occupied Rooms", occupied, "Marked Occupied in inventory")

    c4, c5, c6 = st.columns(3)

    with c4:
        room_metric("Maintenance Rooms", maintenance_count, "Currently blocked")

    with c5:
        room_metric("Occupancy Rate", f"{occupancy_rate:.1f}%",
                    "Based on room status")

    with c6:
        room_metric("Open Operations", open_requests + pending_tasks,
                    f"{open_requests} maintenance / {pending_tasks} housekeeping")

    st.markdown("---")
    left, right = st.columns(2)

    with left:
        st.markdown("#### Room Status Distribution")

        status_data = (
            rooms["status"].value_counts()
            .rename_axis("Status")
            .reset_index(name="Rooms")
        )

        if not status_data.empty:
            fig = px.pie(
                status_data,
                names="Status",
                values="Rooms",
                hole=0.58
            )
            fig.update_layout(
                height=340,
                margin=dict(t=20, b=20, l=10, r=10),
                legend_title_text="Room Status"
            )
            st.plotly_chart(fig, use_container_width=True)

    with right:
        st.markdown("#### Room Type Inventory")

        type_data = (
            rooms.groupby("room_type")
            .size()
            .reset_index(name="Rooms")
        )

        if not type_data.empty:
            fig = px.bar(
                type_data,
                x="room_type",
                y="Rooms",
                text="Rooms"
            )
            fig.update_layout(
                height=340,
                xaxis_title="Room Type",
                yaxis_title="Number of Rooms",
                margin=dict(t=20, b=20, l=10, r=10)
            )
            st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Room Inventory Snapshot")

    st.dataframe(
        rooms,
        use_container_width=True,
        hide_index=True
    )


# ============================================================
# 9. ROOM INVENTORY MANAGEMENT
# ============================================================

def render_inventory(rooms):
    st.markdown('<div class="room-section">Room Inventory Management</div>',
                unsafe_allow_html=True)

    search = st.text_input(
        "Search room by room number or room type",
        placeholder="Example: 101 or Deluxe"
    )

    filtered = rooms.copy()

    if search.strip():
        filtered = filtered[
            filtered["room_id"].astype(str).str.contains(
                search.strip(), case=False
            )
            | filtered["room_type"].astype(str).str.contains(
                search.strip(), case=False
            )
        ]

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("#### Update Room Details")

    room_ids = rooms["room_id"].tolist()

    if not room_ids:
        st.info("No rooms are registered.")
        return

    with st.form("update_room_form"):
        selected_room = st.selectbox(
            "Select Room",
            room_ids
        )

        selected_record = rooms[
            rooms["room_id"] == selected_room
        ].iloc[0]

        st.caption(
            f"Current type: {selected_record['room_type']} | "
            f"Current price: ₹{selected_record['price_per_night']:,.2f} | "
            f"Current status: {selected_record['status']}"
        )

        new_price = st.number_input(
            "Price per Night (₹)",
            min_value=1.0,
            value=float(selected_record["price_per_night"]),
            step=100.0
        )

        new_status = st.selectbox(
            "Room Status",
            ["Available", "Occupied", "Maintenance"],
            index=[
                "Available", "Occupied", "Maintenance"
            ].index(selected_record["status"])
        )

        submitted = st.form_submit_button(
            "Save Room Changes",
            use_container_width=True
        )

        if submitted:
            success, message = update_room_details(
                selected_room,
                new_price,
                new_status
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)

    csv = filtered.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Room Inventory CSV",
        data=csv,
        file_name="hotel_room_inventory.csv",
        mime="text/csv"
    )


# ============================================================
# 10. HOUSEKEEPING MANAGEMENT
# ============================================================

def render_housekeeping(rooms, housekeeping):
    st.markdown('<div class="room-section">Housekeeping Management</div>',
                unsafe_allow_html=True)

    with st.expander("Create New Housekeeping Task", expanded=True):
        with st.form("create_housekeeping_form"):
            room_id = st.selectbox(
                "Select Room",
                rooms["room_id"].tolist(),
                key="housekeeping_room"
            )

            task_date = st.date_input(
                "Task Date",
                value=date.today()
            )

            assigned_to = st.text_input(
                "Assigned Staff Member"
            )

            notes = st.text_area(
                "Task Description / Notes",
                placeholder="Example: Change bed linen, clean bathroom..."
            )

            submitted = st.form_submit_button(
                "Create Housekeeping Task",
                use_container_width=True
            )

            if submitted:
                if not assigned_to.strip():
                    st.error("Enter the staff member's name.")
                else:
                    success, message = create_housekeeping_task(
                        room_id,
                        task_date,
                        assigned_to,
                        notes
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    st.markdown("#### Housekeeping Task Register")

    if housekeeping.empty:
        st.info("No housekeeping tasks found.")
        return

    st.dataframe(
        housekeeping,
        use_container_width=True,
        hide_index=True
    )

    task_ids = housekeeping["task_id"].tolist()

    with st.form("update_housekeeping_form"):
        task_id = st.selectbox(
            "Select Task ID",
            task_ids
        )

        new_status = st.selectbox(
            "Update Task Status",
            ["Pending", "In Progress", "Completed"]
        )

        submitted = st.form_submit_button(
            "Update Housekeeping Status",
            use_container_width=True
        )

        if submitted:
            success, message = update_housekeeping_task(
                task_id,
                new_status
            )

            if success:
                st.success(message)
                st.rerun()
            else:
                st.error(message)


# ============================================================
# 11. MAINTENANCE MANAGEMENT
# ============================================================

def render_maintenance(rooms, maintenance):
    st.markdown('<div class="room-section">Maintenance Management</div>',
                unsafe_allow_html=True)

    with st.expander("Report a Maintenance Issue", expanded=True):
        with st.form("create_maintenance_form"):
            room_id = st.selectbox(
                "Select Room",
                rooms["room_id"].tolist(),
                key="maintenance_room"
            )

            issue = st.text_area(
                "Describe the Issue",
                placeholder="Example: Air conditioner not cooling."
            )

            priority = st.selectbox(
                "Priority",
                ["Low", "Medium", "High", "Urgent"]
            )

            reported_by = st.text_input(
                "Reported By",
                placeholder="Staff member name"
            )

            submitted = st.form_submit_button(
                "Submit Maintenance Request",
                use_container_width=True
            )

            if submitted:
                if not issue.strip():
                    st.error("Describe the maintenance issue.")
                elif not reported_by.strip():
                    st.error("Enter who reported the issue.")
                else:
                    success, message = create_maintenance_request(
                        room_id,
                        issue,
                        priority,
                        reported_by
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)

    st.markdown("#### Maintenance Request Register")

    if maintenance.empty:
        st.info("No maintenance requests found.")
        return

    st.dataframe(
        maintenance,
        use_container_width=True,
        hide_index=True
    )

    unresolved = maintenance[
        maintenance["request_status"] != "Resolved"
    ]

    if not unresolved.empty:
        with st.form("update_maintenance_form"):
            request_id = st.selectbox(
                "Select Request ID",
                unresolved["request_id"].tolist()
            )

            new_status = st.selectbox(
                "Request Status",
                ["Open", "In Progress", "Resolved"]
            )

            resolution_notes = st.text_area(
                "Resolution Notes",
                placeholder="Describe the repair completed..."
            )

            submitted = st.form_submit_button(
                "Update Maintenance Request",
                use_container_width=True
            )

            if submitted:
                if new_status == "Resolved" and not resolution_notes.strip():
                    st.error(
                        "Enter resolution notes before resolving the request."
                    )
                else:
                    success, message = update_maintenance_request(
                        request_id,
                        new_status,
                        resolution_notes
                    )

                    if success:
                        st.success(message)
                        st.rerun()
                    else:
                        st.error(message)


# ============================================================
# 12. ROOM PERFORMANCE ANALYTICS
# ============================================================

def render_room_analytics(rooms, performance):
    st.markdown('<div class="room-section">Room Performance Analytics</div>',
                unsafe_allow_html=True)

    if performance.empty:
        st.info("No room performance data is available.")
        return

    total_booking_value = performance["booking_value"].sum()
    total_bookings = performance["total_bookings"].sum()

    c1, c2, c3 = st.columns(3)

    with c1:
        room_metric(
            "Booking Value",
            f"₹{total_booking_value:,.0f}",
            "Value of non-cancelled bookings"
        )

    with c2:
        room_metric(
            "Total Bookings",
            f"{int(total_bookings):,}",
            "Bookings associated with rooms"
        )

    with c3:
        room_metric(
            "Room Categories",
            len(performance),
            "Distinct room types"
        )

    st.markdown("#### Room Type Performance")

    st.dataframe(
        performance,
        use_container_width=True,
        hide_index=True
    )

    left, right = st.columns(2)

    with left:
        fig = px.bar(
            performance,
            x="room_type",
            y="booking_value",
            text_auto=".2s",
            title="Booking Value by Room Type"
        )
        fig.update_layout(
            height=350,
            xaxis_title="Room Type",
            yaxis_title="Booking Value (₹)"
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.bar(
            performance,
            x="room_type",
            y="total_bookings",
            text="total_bookings",
            title="Bookings by Room Type"
        )
        fig.update_layout(
            height=350,
            xaxis_title="Room Type",
            yaxis_title="Number of Bookings"
        )
        st.plotly_chart(fig, use_container_width=True)

    st.caption(
        "Booking value is based on non-cancelled reservation amounts. "
        "It is not the same as collected payment revenue."
    )


# ============================================================
# 13. MAIN ROOM MANAGEMENT PAGE
# ============================================================

def render_room_page():
    apply_room_theme()

    try:
        ensure_room_operations_schema()

        rooms = load_room_data()
        housekeeping = load_housekeeping_data()
        maintenance = load_maintenance_data()
        performance = load_room_performance()

    except Exception as error:
        st.error(f"Unable to load Room Management data: {error}")
        st.info(
            "Check that the existing database is available and that "
            "the original room, booking and housekeeping tables exist."
        )
        return

    st.markdown(
        '<div class="room-title">Room Management</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="room-subtitle">'
        'Hotel inventory, housekeeping, maintenance and room performance'
        '</div>',
        unsafe_allow_html=True
    )

    if rooms.empty:
        st.warning(
            "No rooms found in the database. Check your room inventory."
        )
        return

    tabs = st.tabs([
        "Room Overview",
        "Room Inventory",
        "Housekeeping",
        "Maintenance",
        "Performance Analytics"
    ])

    with tabs[0]:
        render_room_overview(
            rooms, housekeeping, maintenance
        )

    with tabs[1]:
        render_inventory(rooms)

    with tabs[2]:
        render_housekeeping(rooms, housekeeping)

    with tabs[3]:
        render_maintenance(rooms, maintenance)

    with tabs[4]:
        render_room_analytics(rooms, performance)
