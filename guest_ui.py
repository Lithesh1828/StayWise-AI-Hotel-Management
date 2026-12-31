
import streamlit as st
import pandas as pd

from database.db_setup import get_connection
from database.booking_service import create_guest


def load_guest_data():
    """Load guest details and booking statistics from SQLite."""

    connection = get_connection()

    guests_query = """
        SELECT
            g.guest_id,
            g.full_name,
            g.email,
            g.phone,
            g.created_at,
            COUNT(
                CASE WHEN b.status != 'Cancelled'
                THEN b.booking_id END
            ) AS booking_count,
            COALESCE(
                SUM(
                    CASE WHEN b.status != 'Cancelled'
                    THEN b.total_amount ELSE 0 END
                ), 0
            ) AS booking_value,
            MAX(
                CASE WHEN b.status != 'Cancelled'
                THEN b.check_out_date END
            ) AS last_checkout
        FROM guests g
        LEFT JOIN bookings b
            ON g.guest_id = b.guest_id
        GROUP BY
            g.guest_id,
            g.full_name,
            g.email,
            g.phone,
            g.created_at
        ORDER BY g.guest_id DESC
    """

    guests = pd.read_sql_query(guests_query, connection)

    history_query = """
        SELECT
            b.booking_id,
            b.guest_id,
            b.room_id,
            b.check_in_date,
            b.check_out_date,
            b.booking_source,
            b.status,
            b.total_amount,
            r.room_type
        FROM bookings b
        JOIN rooms r
            ON b.room_id = r.room_id
        ORDER BY b.check_in_date DESC
    """

    history = pd.read_sql_query(history_query, connection)

    connection.close()

    return guests, history


def assign_segment(booking_count):
    if booking_count >= 5:
        return "VIP"
    elif booking_count >= 2:
        return "Returning"
    elif booking_count == 1:
        return "New"
    return "Unbooked"


def render_guest_page():

    st.markdown(
        """
        <style>
        .guest-heading {
            font-size: 30px;
            font-weight: 750;
            margin-bottom: 3px;
        }
        .guest-subheading {
            color: #8b95a5;
            margin-bottom: 22px;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="guest-heading">Guest Relationship Management</div>',
        unsafe_allow_html=True
    )
    st.markdown(
        '<div class="guest-subheading">'
        'Manage guest records, understand customer behaviour, '
        'and identify valuable returning customers.'
        '</div>',
        unsafe_allow_html=True
    )

    guests, history = load_guest_data()

    if guests.empty:
        guests["segment"] = []
    else:
        guests["segment"] = guests["booking_count"].apply(assign_segment)

    # -------------------------
    # OVERVIEW METRICS
    # -------------------------

    total_guests = len(guests)

    repeat_guests = (
        int((guests["booking_count"] >= 2).sum())
        if total_guests else 0
    )

    vip_guests = (
        int((guests["segment"] == "VIP").sum())
        if total_guests else 0
    )

    total_booking_value = (
        float(guests["booking_value"].sum())
        if total_guests else 0
    )

    average_bookings = (
        float(guests["booking_count"].mean())
        if total_guests else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total Guests", f"{total_guests:,}")
    col2.metric("Repeat Guests", f"{repeat_guests:,}")
    col3.metric("VIP Guests", f"{vip_guests:,}")
    col4.metric("Booking Value", f"₹{total_booking_value:,.0f}")

    st.caption(
        f"Average active bookings per registered guest: "
        f"{average_bookings:.2f}"
    )

    st.divider()

    overview_tab, directory_tab, profile_tab, add_tab = st.tabs(
        [
            "Customer Overview",
            "Guest Directory",
            "Guest Profile",
            "Register Guest"
        ]
    )

    # -------------------------
    # TAB 1: CUSTOMER OVERVIEW
    # -------------------------

    with overview_tab:

        st.subheader("Customer Segmentation")

        if guests.empty:
            st.info("No guest records available yet.")
        else:
            segment_counts = (
                guests["segment"]
                .value_counts()
                .reindex(
                    ["VIP", "Returning", "New", "Unbooked"],
                    fill_value=0
                )
                .rename_axis("Customer Segment")
                .reset_index(name="Guests")
            )

            left, right = st.columns(2)

            with left:
                st.markdown("**Guest distribution**")
                st.bar_chart(
                    segment_counts.set_index("Customer Segment")
                )

            with right:
                st.markdown("**Highest booking value**")

                top_guests = (
                    guests.sort_values(
                        "booking_value",
                        ascending=False
                    )
                    [["full_name", "booking_count", "booking_value"]]
                    .head(5)
                    .copy()
                )

                top_guests["booking_value"] = (
                    top_guests["booking_value"]
                    .map(lambda x: f"₹{x:,.0f}")
                )

                st.dataframe(
                    top_guests,
                    use_container_width=True,
                    hide_index=True
                )

        st.caption(
            "Booking value is the sum of non-cancelled reservation values. "
            "It is not confirmed collected revenue or profit."
        )

    # -------------------------
    # TAB 2: GUEST DIRECTORY
    # -------------------------

    with directory_tab:

        st.subheader("Guest Directory")

        search = st.text_input(
            "Search by guest name, email, or phone",
            key="guest_search"
        )

        segment_filter = st.selectbox(
            "Filter by customer segment",
            ["All", "VIP", "Returning", "New", "Unbooked"]
        )

        filtered = guests.copy()

        if search:
            search_lower = search.lower()

            mask = (
                filtered["full_name"].fillna("").str.lower().str.contains(
                    search_lower, regex=False
                )
                | filtered["email"].fillna("").str.lower().str.contains(
                    search_lower, regex=False
                )
                | filtered["phone"].fillna("").str.lower().str.contains(
                    search_lower, regex=False
                )
            )

            filtered = filtered[mask]

        if segment_filter != "All":
            filtered = filtered[
                filtered["segment"] == segment_filter
            ]

        display = filtered[
            [
                "guest_id",
                "full_name",
                "email",
                "phone",
                "booking_count",
                "booking_value",
                "segment"
            ]
        ].copy()

        display["booking_value"] = display["booking_value"].map(
            lambda x: f"₹{x:,.0f}"
        )

        display = display.rename(
            columns={
                "guest_id": "Guest ID",
                "full_name": "Guest Name",
                "email": "Email",
                "phone": "Phone",
                "booking_count": "Bookings",
                "booking_value": "Booking Value",
                "segment": "Segment"
            }
        )

        st.dataframe(
            display,
            use_container_width=True,
            hide_index=True
        )

        st.caption(f"Showing {len(filtered)} of {total_guests} guests.")

    # -------------------------
    # TAB 3: GUEST PROFILE
    # -------------------------

    with profile_tab:

        st.subheader("Guest Profile")

        if guests.empty:
            st.info("Register a guest to view their profile.")
        else:
            guest_options = {
                f"{row.full_name} (ID: {row.guest_id})": row.guest_id
                for row in guests.itertuples()
            }

            selected_label = st.selectbox(
                "Select a guest",
                list(guest_options.keys())
            )

            selected_id = guest_options[selected_label]

            guest = guests[
                guests["guest_id"] == selected_id
            ].iloc[0]

            st.markdown(f"### {guest['full_name']}")
            st.write(f"**Email:** {guest['email'] or 'Not provided'}")
            st.write(f"**Phone:** {guest['phone'] or 'Not provided'}")
            st.write(f"**Customer Segment:** {guest['segment']}")

            p1, p2, p3 = st.columns(3)

            p1.metric(
                "Bookings",
                int(guest["booking_count"])
            )

            p2.metric(
                "Booking Value",
                f"₹{guest['booking_value']:,.0f}"
            )

            p3.metric(
                "Last Checkout",
                str(guest["last_checkout"] or "No stay yet")
            )

            guest_history = history[
                history["guest_id"] == selected_id
            ].copy()

            st.markdown("#### Reservation History")

            if guest_history.empty:
                st.info("This guest has no reservations.")
            else:
                st.dataframe(
                    guest_history[
                        [
                            "booking_id",
                            "room_id",
                            "room_type",
                            "check_in_date",
                            "check_out_date",
                            "booking_source",
                            "status",
                            "total_amount"
                        ]
                    ],
                    use_container_width=True,
                    hide_index=True
                )

    # -------------------------
    # TAB 4: REGISTER GUEST
    # -------------------------

    with add_tab:

        st.subheader("Register a New Guest")

        with st.form("register_guest_form"):

            full_name = st.text_input("Full Name")
            email = st.text_input("Email Address")
            phone = st.text_input("Phone Number")

            submitted = st.form_submit_button(
                "Register Guest",
                use_container_width=True
            )

            if submitted:

                if not full_name.strip():
                    st.error("Guest name is required.")

                elif email.strip() and (
                    "@" not in email or "." not in email.split("@")[-1]
                ):
                    st.error("Enter a valid email address.")

                else:
                    try:
                        guest_id = create_guest(
                            full_name=full_name.strip(),
                            email=email.strip() or None,
                            phone=phone.strip() or None
                        )

                        st.success(
                            f"Guest registered successfully. "
                            f"Guest ID: {guest_id}"
                        )

                        st.rerun()

                    except (ValueError, Exception) as error:
                        st.error(f"Could not register guest: {error}")
