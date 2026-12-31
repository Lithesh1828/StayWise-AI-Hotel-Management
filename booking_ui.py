
import streamlit as st
import pandas as pd
import plotly.express as px

from datetime import date, timedelta

from database.db_setup import get_connection

from database.booking_service import (
    create_guest,
    create_booking,
    get_available_rooms,
    get_all_bookings,
    cancel_booking
)


# ==========================================
# PAGE HEADER
# ==========================================

def render_booking_page():

    st.markdown("""
    <style>
    .booking-header {
        font-size: 30px;
        font-weight: 750;
        color: #172B4D;
    }

    .booking-subtitle {
        color: #718096;
        margin-bottom: 22px;
    }

    .booking-card {
        background: white;
        border: 1px solid #E5EAF1;
        border-radius: 12px;
        padding: 17px;
    }

    .booking-label {
        color: #718096;
        font-size: 12px;
        font-weight: 600;
    }

    .booking-value {
        color: #172B4D;
        font-size: 25px;
        font-weight: 750;
        margin-top: 6px;
    }

    </style>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="booking-header">Reservation Management</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="booking-subtitle">'
        'Manage reservations, room availability and guest bookings.'
        '</div>',
        unsafe_allow_html=True
    )

    # ======================================
    # LOAD DATABASE INFORMATION
    # ======================================

    bookings = get_all_bookings()

    connection = get_connection()

    rooms = pd.read_sql_query(
        """
        SELECT room_id, room_type, price_per_night, status
        FROM rooms
        ORDER BY room_id
        """,
        connection
    )

    connection.close()

    bookings_df = pd.DataFrame(bookings)

    if bookings_df.empty:

        bookings_df = pd.DataFrame(
            columns=[
                "booking_id",
                "guest_name",
                "room_id",
                "room_type",
                "check_in_date",
                "check_out_date",
                "booking_source",
                "status",
                "total_amount"
            ]
        )

    # ======================================
    # BOOKING METRICS
    # ======================================

    active_bookings = bookings_df[
        bookings_df["status"].isin(
            ["Pending", "Confirmed", "Checked-in"]
        )
    ]

    confirmed = bookings_df[
        bookings_df["status"] == "Confirmed"
    ]

    checked_in = bookings_df[
        bookings_df["status"] == "Checked-in"
    ]

    cancelled = bookings_df[
        bookings_df["status"] == "Cancelled"
    ]

    total_revenue = pd.to_numeric(
        bookings_df["total_amount"],
        errors="coerce"
    ).fillna(0)

    metrics = [
        ("TOTAL RESERVATIONS", len(bookings_df)),
        ("ACTIVE RESERVATIONS", len(active_bookings)),
        ("CONFIRMED BOOKINGS", len(confirmed)),
        ("CANCELLED BOOKINGS", len(cancelled))
    ]

    cols = st.columns(4)

    for col, (label, value) in zip(cols, metrics):

        with col:

            st.markdown(f"""
            <div class="booking-card">
                <div class="booking-label">{label}</div>
                <div class="booking-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    # ======================================
    # TABS
    # ======================================

    tab1, tab2, tab3 = st.tabs([
        "➕ New Reservation",
        "📅 Availability Calendar",
        "📋 Manage Reservations"
    ])

    # ======================================
    # TAB 1: CREATE RESERVATION
    # ======================================

    with tab1:

        st.subheader("Create New Reservation")

        st.caption(
            "Register the guest, select dates and reserve an available room."
        )

        col1, col2 = st.columns(2)

        with col1:

            guest_name = st.text_input(
                "Guest Full Name",
                placeholder="Enter guest name"
            )

            guest_email = st.text_input(
                "Email Address",
                placeholder="guest@example.com"
            )

            guest_phone = st.text_input(
                "Phone Number",
                placeholder="Enter phone number"
            )

        with col2:

            check_in = st.date_input(
                "Check-in Date",
                value=date.today() + timedelta(days=1),
                min_value=date.today()
            )

            check_out = st.date_input(
                "Check-out Date",
                value=date.today() + timedelta(days=2),
                min_value=date.today() + timedelta(days=1)
            )

            booking_source = st.selectbox(
                "Booking Source",
                [
                    "Direct Website",
                    "Booking.com",
                    "MakeMyTrip",
                    "Walk-in",
                    "Phone"
                ]
            )

        # DATE VALIDATION

        valid_dates = check_out > check_in

        if valid_dates:

            nights = (check_out - check_in).days

            available_rooms = get_available_rooms(
                check_in.isoformat(),
                check_out.isoformat()
            )

        else:

            nights = 0
            available_rooms = []

            st.error(
                "Check-out date must be after check-in date."
            )

        st.divider()

        st.markdown("### Available Rooms")

        if valid_dates:

            if available_rooms:

                room_options = {
                    (
                        f"Room {room['room_id']} | "
                        f"{room['room_type']} | "
                        f"₹{room['price_per_night']:,.0f}/night"
                    ): room

                    for room in available_rooms
                }

                selected_room_label = st.selectbox(
                    "Select Room",
                    list(room_options.keys())
                )

                selected_room = room_options[
                    selected_room_label
                ]

                total_amount = (
                    selected_room["price_per_night"] * nights
                )

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "Duration",
                    f"{nights} Nights"
                )

                c2.metric(
                    "Price Per Night",
                    f"₹{selected_room['price_per_night']:,.0f}"
                )

                c3.metric(
                    "Total Booking Amount",
                    f"₹{total_amount:,.0f}"
                )

                st.info(
                    "This is the room charge before any applicable taxes, "
                    "discounts or additional services."
                )

                if st.button(
                    "Confirm Reservation",
                    type="primary",
                    use_container_width=True
                ):

                    if not guest_name.strip():

                        st.error(
                            "Please enter the guest's full name."
                        )

                    elif (
                        guest_email
                        and (
                            "@" not in guest_email
                            or "." not in guest_email.split("@")[-1]
                        )
                    ):

                        st.error(
                            "Please enter a valid email address."
                        )

                    else:

                        try:

                            guest_id = create_guest(
                                full_name=guest_name,
                                email=guest_email or None,
                                phone=guest_phone or None
                            )

                            result = create_booking(
                                guest_id=guest_id,
                                room_id=selected_room["room_id"],
                                check_in=check_in.isoformat(),
                                check_out=check_out.isoformat(),
                                booking_source=booking_source
                            )

                            st.success(
                                f"Reservation #{result['booking_id']} "
                                "created successfully!"
                            )

                            st.balloons()

                            st.rerun()

                        except Exception as error:

                            st.error(str(error))

            else:

                st.warning(
                    "No rooms are available for these dates."
                )

        # ==================================
        # TAB 2: ROOM AVAILABILITY CALENDAR
        # ==================================

    with tab2:

        st.subheader("Room Availability Calendar")

        st.caption(
            "View active reservations across the hotel's room inventory."
        )

        calendar_col1, calendar_col2 = st.columns(2)

        with calendar_col1:

            calendar_start = st.date_input(
                "Calendar Start Date",
                value=date.today(),
                key="calendar_start"
            )

        with calendar_col2:

            calendar_end = st.date_input(
                "Calendar End Date",
                value=date.today() + timedelta(days=30),
                key="calendar_end"
            )

        if calendar_end <= calendar_start:

            st.error(
                "Calendar end date must be after the start date."
            )

        else:

            calendar_bookings = bookings_df[
                bookings_df["status"].isin(
                    ["Pending", "Confirmed", "Checked-in"]
                )
            ].copy()

            if not calendar_bookings.empty:

                calendar_bookings["check_in_date"] = pd.to_datetime(
                    calendar_bookings["check_in_date"]
                )

                calendar_bookings["check_out_date"] = pd.to_datetime(
                    calendar_bookings["check_out_date"]
                )

                calendar_bookings = calendar_bookings[
                    (
                        calendar_bookings["check_in_date"]
                        < pd.Timestamp(calendar_end)
                    )
                    &
                    (
                        calendar_bookings["check_out_date"]
                        > pd.Timestamp(calendar_start)
                    )
                ]

                calendar_bookings["Room"] = (
                    "Room " +
                    calendar_bookings["room_id"].astype(str)
                )

                calendar_bookings["Guest"] = (
                    calendar_bookings["guest_name"]
                )

                calendar_bookings["Booking Period"] = (
                    calendar_bookings["check_in_date"].dt.strftime("%d %b")
                    + " – "
                    + calendar_bookings["check_out_date"].dt.strftime("%d %b")
                )

                fig = px.timeline(
                    calendar_bookings,
                    x_start="check_in_date",
                    x_end="check_out_date",
                    y="Room",
                    color="status",
                    hover_name="Guest",
                    hover_data=[
                        "booking_id",
                        "Booking Period",
                        "booking_source"
                    ],
                    color_discrete_map={
                        "Confirmed": "#3978D5",
                        "Pending": "#E5A43B",
                        "Checked-in": "#16A36A"
                    }
                )

                fig.update_yaxes(
                    autorange="reversed"
                )

                fig.update_layout(
                    height=650,
                    plot_bgcolor="white",
                    paper_bgcolor="white",
                    xaxis_title="Reservation Dates",
                    yaxis_title="Hotel Rooms",
                    legend_title="Booking Status",
                    margin=dict(
                        l=20,
                        r=20,
                        t=25,
                        b=20
                    )
                )

                fig.update_xaxes(
                    range=[
                        pd.Timestamp(calendar_start),
                        pd.Timestamp(calendar_end)
                    ]
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )

            else:

                st.info(
                    "No active reservations found for this calendar period."
                )

            st.caption(
                "Reservation bars include check-in dates but exclude "
                "check-out dates."
            )

        # ROOM INVENTORY SUMMARY

        st.markdown("### Room Inventory")

        inventory = rooms.groupby(
            "room_type"
        ).agg(
            Total_Rooms=("room_id", "count"),
            Average_Price=("price_per_night", "mean")
        ).reset_index()

        st.dataframe(
            inventory,
            use_container_width=True,
            hide_index=True
        )

    # ======================================
    # TAB 3: MANAGE RESERVATIONS
    # ======================================

    with tab3:

        st.subheader("Reservation Records")

        search_col, status_col = st.columns(2)

        with search_col:

            search = st.text_input(
                "Search by guest or booking ID",
                placeholder="Enter guest name or booking ID"
            )

        with status_col:

            status_filter = st.selectbox(
                "Filter by status",
                [
                    "All",
                    "Pending",
                    "Confirmed",
                    "Checked-in",
                    "Checked-out",
                    "Cancelled"
                ]
            )

        filtered = bookings_df.copy()

        if search.strip():

            filtered = filtered[
                filtered["guest_name"].astype(str).str.contains(
                    search.strip(),
                    case=False,
                    na=False
                )
                |
                filtered["booking_id"].astype(str).str.contains(
                    search.strip(),
                    case=False,
                    na=False
                )
            ]

        if status_filter != "All":

            filtered = filtered[
                filtered["status"] == status_filter
            ]

        display_columns = [
            "booking_id",
            "guest_name",
            "room_id",
            "room_type",
            "check_in_date",
            "check_out_date",
            "booking_source",
            "status",
            "total_amount"
        ]

        if filtered.empty:

            st.info("No matching reservations found.")

        else:

            display = filtered[display_columns].copy()

            display.columns = [
                "Booking ID",
                "Guest",
                "Room",
                "Room Type",
                "Check-in",
                "Check-out",
                "Source",
                "Status",
                "Amount (₹)"
            ]

            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(filtered)} reservation(s)."
            )

            # CANCEL RESERVATION

            st.divider()

            st.markdown("### Cancel Reservation")

            cancellable = filtered[
                filtered["status"].isin(
                    ["Pending", "Confirmed"]
                )
            ]

            if not cancellable.empty:

                booking_options = {
                    (
                        f"Booking #{row['booking_id']} - "
                        f"{row['guest_name']} - "
                        f"Room {row['room_id']}"
                    ): row["booking_id"]

                    for _, row in cancellable.iterrows()
                }

                selected_booking = st.selectbox(
                    "Select reservation",
                    list(booking_options.keys())
                )

                if st.button(
                    "Cancel Selected Reservation",
                    type="secondary"
                ):

                    try:

                        cancel_booking(
                            booking_options[selected_booking]
                        )

                        st.success(
                            "Reservation cancelled successfully."
                        )

                        st.rerun()

                    except Exception as error:

                        st.error(str(error))

            else:

                st.info(
                    "No cancellable reservations in this filtered list."
                )


# ==========================================
# END OF BOOKING INTERFACE
# ==========================================
