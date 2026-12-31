
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from datetime import date, timedelta
from database.db_setup import get_connection


# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="StayWise | Hotel Management",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded"
)

from theme import apply_global_theme

apply_global_theme()


# ============================================================
# 2. PROFESSIONAL THEME
# ============================================================

st.markdown("""
<style>
    .stApp {
        background: linear-gradient(
            135deg, #F0F7FF 0%, #F8FAFF 55%, #F0FDFA 100%
        );
    }

    [data-testid="stSidebar"] {
        background-color: #14243A;
    }

    [data-testid="stSidebar"] * {
        color: #FFFFFF !important;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }

    .main-title {
        font-size: 32px;
        font-weight: 800;
        color: #2563EB;
        margin-bottom: 3px;
    }

    .subtitle {
        color: #64748B;
        font-size: 14px;
        margin-bottom: 25px;
    }

    .metric-card {
        background: #FFFFFF;
        padding: 19px;
        border-radius: 14px;
        border: 1px solid #D8E7FA;
        box-shadow: 0 3px 12px rgba(37, 99, 235, 0.05);
        min-height: 120px;
    }

    .metric-label {
        color: #64748B;
        font-size: 12px;
        font-weight: 700;
        letter-spacing: 0.4px;
    }

    .metric-value {
        color: #1D4ED8;
        font-size: 27px;
        font-weight: 800;
        margin-top: 9px;
    }

    .metric-note {
        color: #0F766E;
        font-size: 12px;
        margin-top: 5px;
    }

    .section-title {
        font-size: 20px;
        font-weight: 750;
        color: #0F766E;
        margin-top: 18px;
        margin-bottom: 12px;
    }

    div[data-testid="stDataFrame"] {
        background: white;
        border-radius: 10px;
    }

    div.stButton > button,
    div.stDownloadButton > button {
        background: linear-gradient(90deg, #0D9488, #2563EB);
        color: white;
        border: none;
        border-radius: 8px;
        font-weight: 650;
    }

    #MainMenu, footer {
        visibility: hidden;
    }
</style>
""", unsafe_allow_html=True)


# ============================================================
# 3. SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:

    st.markdown("# 🏨 StayWise")
    st.caption("HOTEL MANAGEMENT SYSTEM")

    st.divider()

    st.markdown("### MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Room Management",
            "Booking Management",
            "Guest Management",
            "Billing & Payments",
            "AI Analytics"
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("### HOTEL DETAILS")
    st.write("🏢 Grand Stay Hotel")
    st.write("📍 Visakhapatnam, India")

    st.divider()

    st.caption("Hotel Management System v2.0")


# ============================================================
# 4. DATABASE DATA LOADING
# ============================================================

def load_dashboard_data():

    connection = get_connection()

    try:

        rooms = pd.read_sql_query("""
            SELECT room_id, room_type, price_per_night, status
            FROM rooms
            ORDER BY room_id
        """, connection)

        bookings = pd.read_sql_query("""
            SELECT
                b.booking_id,
                b.guest_id,
                b.room_id,
                b.check_in_date,
                b.check_out_date,
                b.booking_source,
                b.status,
                b.total_amount,
                b.created_at,
                g.full_name AS guest_name,
                r.room_type
            FROM bookings b
            LEFT JOIN guests g ON b.guest_id = g.guest_id
            LEFT JOIN rooms r ON b.room_id = r.room_id
            ORDER BY b.booking_id DESC
        """, connection)

        payments = pd.read_sql_query("""
            SELECT
                p.payment_id,
                p.booking_id,
                p.amount,
                p.payment_method,
                p.payment_status,
                p.paid_at
            FROM payments p
            ORDER BY p.payment_id DESC
        """, connection)

        guests = pd.read_sql_query("""
            SELECT
                guest_id,
                full_name,
                email,
                created_at
            FROM guests
        """, connection)

        return rooms, bookings, payments, guests

    finally:
        connection.close()


# ============================================================
# 5. DATE FILTER
# ============================================================

def get_reporting_dates():

    today = date.today()

    period = st.selectbox(
        "Reporting Period",
        [
            "Last 7 Days",
            "Last 30 Days",
            "Last 90 Days",
            "This Month",
            "This Year",
            "Custom Range"
        ]
    )

    if period == "Last 7 Days":
        start_date = today - timedelta(days=6)
        end_date = today

    elif period == "Last 30 Days":
        start_date = today - timedelta(days=29)
        end_date = today

    elif period == "Last 90 Days":
        start_date = today - timedelta(days=89)
        end_date = today

    elif period == "This Month":
        start_date = today.replace(day=1)
        end_date = today

    elif period == "This Year":
        start_date = today.replace(month=1, day=1)
        end_date = today

    else:

        selected_dates = st.date_input(
            "Choose reporting dates",
            value=(
                today - timedelta(days=29),
                today
            ),
            max_value=today
        )

        if (
            not isinstance(selected_dates, (tuple, list))
            or len(selected_dates) != 2
        ):
            st.info("Select both a start date and an end date.")
            return None, None

        start_date, end_date = selected_dates

        if start_date > end_date:
            st.error("Start date cannot be after end date.")
            return None, None

    return start_date, end_date


# ============================================================
# 6. DATA PROCESSING
# ============================================================

def prepare_dashboard_data(
    rooms, bookings, payments, guests,
    start_date, end_date
):

    # --------------------------------------------------------
    # DATE CONVERSION
    # --------------------------------------------------------

    for column in ["check_in_date", "check_out_date", "created_at"]:
        bookings[column] = pd.to_datetime(
            bookings[column], errors="coerce"
        )

    payments["paid_at"] = pd.to_datetime(
        payments["paid_at"], errors="coerce"
    )

    guests["created_at"] = pd.to_datetime(
        guests["created_at"], errors="coerce"
    )

    # Compare calendar dates to avoid timestamp boundary issues.

    payments["payment_date"] = payments["paid_at"].dt.date
    bookings["booking_date"] = bookings["created_at"].dt.date
    guests["guest_date"] = guests["created_at"].dt.date

    # --------------------------------------------------------
    # REPORTING PERIOD FILTERS
    # --------------------------------------------------------

    period_bookings = bookings[
        bookings["booking_date"].between(start_date, end_date)
    ].copy()

    completed_payments = payments[
        payments["payment_status"]
        .astype(str)
        .str.strip()
        .str.casefold()
        .eq("completed")
    ].copy()

    period_payments = completed_payments[
        completed_payments["payment_date"].between(
            start_date, end_date
        )
    ].copy()

    period_guests = guests[
        guests["guest_date"].between(start_date, end_date)
    ].copy()

    # --------------------------------------------------------
    # REVENUE AND ROOM METRICS
    # --------------------------------------------------------

    revenue = float(period_payments["amount"].sum())

    total_rooms = len(rooms)

    occupied_rooms = int(
        (rooms["status"] == "Occupied").sum()
    )

    available_rooms = int(
        (rooms["status"] == "Available").sum()
    )

    maintenance_rooms = int(
        (rooms["status"] == "Maintenance").sum()
    )

    occupancy_rate = (
        occupied_rooms / total_rooms * 100
        if total_rooms else 0
    )

    # --------------------------------------------------------
    # BOOKING METRICS
    # --------------------------------------------------------

    total_bookings = len(period_bookings)

    cancelled_bookings = int(
        (period_bookings["status"] == "Cancelled").sum()
    )

    active_bookings = int(
        period_bookings["status"].isin([
            "Pending",
            "Confirmed",
            "Checked-in",
            "Checked-out"
        ]).sum()
    )

    # --------------------------------------------------------
    # OUTSTANDING BALANCE
    # --------------------------------------------------------

    outstanding = 0.0

    for _, booking in period_bookings.iterrows():

        if booking["status"] == "Cancelled":
            continue

        booking_payments = completed_payments[
            completed_payments["booking_id"]
            == booking["booking_id"]
        ]["amount"].sum()

        outstanding += max(
            float(booking["total_amount"]) - float(booking_payments),
            0
        )

    # --------------------------------------------------------
    # COLLECTED REVENUE TREND
    # --------------------------------------------------------

    if not period_payments.empty:

        revenue_trend = (
            period_payments
            .groupby("payment_date", as_index=False)["amount"]
            .sum()
            .rename(columns={
                "payment_date": "Date",
                "amount": "Revenue"
            })
            .sort_values("Date")
        )

    else:

        revenue_trend = pd.DataFrame(
            columns=["Date", "Revenue"]
        )

    # --------------------------------------------------------
    # BOOKING SOURCE DISTRIBUTION
    # --------------------------------------------------------

    sources = (
        period_bookings
        .groupby("booking_source", dropna=False)
        .size()
        .reset_index(name="Bookings")
    )

    sources["booking_source"] = (
        sources["booking_source"].fillna("Not specified")
    )

    # --------------------------------------------------------
    # OCCUPANCY BY ROOM TYPE
    # --------------------------------------------------------

    room_type_data = (
        rooms.groupby("room_type")
        .agg(
            Total=("room_id", "count"),
            Occupied=("status", lambda x: (x == "Occupied").sum()),
            Available=("status", lambda x: (x == "Available").sum()),
            Maintenance=("status", lambda x: (x == "Maintenance").sum())
        )
        .reset_index()
    )

    # --------------------------------------------------------
    # ADR AND REVPAR
    # --------------------------------------------------------

    stay_revenue = 0.0
    occupied_room_nights = 0

    start = pd.Timestamp(start_date)
    end_exclusive = pd.Timestamp(end_date) + pd.Timedelta(days=1)

    stay_bookings = bookings[
        bookings["status"].isin(["Checked-in", "Checked-out"])
    ]

    for _, booking in stay_bookings.iterrows():

        check_in = booking["check_in_date"]
        check_out = booking["check_out_date"]

        if pd.isna(check_in) or pd.isna(check_out):
            continue

        total_nights = (check_out - check_in).days

        if total_nights <= 0:
            continue

        overlap_start = max(check_in, start)
        overlap_end = min(check_out, end_exclusive)

        overlap_nights = max(
            (overlap_end - overlap_start).days,
            0
        )

        if overlap_nights <= 0:
            continue

        nightly_rate = (
            float(booking["total_amount"]) / total_nights
        )

        stay_revenue += nightly_rate * overlap_nights
        occupied_room_nights += overlap_nights

    available_room_nights = total_rooms * (
        (end_date - start_date).days + 1
    )

    adr = (
        stay_revenue / occupied_room_nights
        if occupied_room_nights else 0
    )

    revpar = (
        stay_revenue / available_room_nights
        if available_room_nights else 0
    )

    # --------------------------------------------------------
    # RECENT BOOKINGS
    # --------------------------------------------------------

    recent = bookings.head(8).copy()

    recent = recent[[
        "booking_id",
        "guest_name",
        "room_id",
        "check_in_date",
        "status",
        "total_amount"
    ]]

    recent = recent.rename(columns={
        "booking_id": "Booking ID",
        "guest_name": "Guest",
        "room_id": "Room",
        "check_in_date": "Check-in",
        "status": "Status",
        "total_amount": "Booking Value"
    })

    if not recent.empty:

        recent["Check-in"] = recent["Check-in"].dt.strftime(
            "%d %b %Y"
        )

        recent["Booking Value"] = recent["Booking Value"].map(
            lambda x: f"₹{float(x):,.2f}"
        )

    # --------------------------------------------------------
    # RECENT PAYMENTS
    # --------------------------------------------------------

    recent_payments = period_payments.head(8).copy()

    return {
        "revenue": revenue,
        "rooms": total_rooms,
        "occupied": occupied_rooms,
        "available": available_rooms,
        "maintenance": maintenance_rooms,
        "occupancy_rate": occupancy_rate,
        "bookings": total_bookings,
        "active_bookings": active_bookings,
        "cancelled": cancelled_bookings,
        "guests": len(period_guests),
        "outstanding": outstanding,
        "adr": adr,
        "revpar": revpar,
        "revenue_trend": revenue_trend,
        "sources": sources,
        "room_types": room_type_data,
        "recent": recent,
        "recent_payments": recent_payments
    }


# ============================================================
# 7. KPI CARD
# ============================================================

def metric_card(label, value, note):

    st.markdown(f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


# ============================================================
# 8. EXECUTIVE DASHBOARD
# ============================================================

def render_dashboard():

    st.markdown(
        '<div class="main-title">Executive Dashboard</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="subtitle">'
        'Real-time operational and financial overview of Grand Stay Hotel'
        '</div>',
        unsafe_allow_html=True
    )

    start_date, end_date = get_reporting_dates()

    if start_date is None:
        return

    try:

        rooms, bookings, payments, guests = load_dashboard_data()

        data = prepare_dashboard_data(
            rooms,
            bookings,
            payments,
            guests,
            start_date,
            end_date
        )

    except Exception as error:

        st.error(f"Dashboard database error: {error}")

        st.info(
            "Check your existing database tables and column names. "
            "Do not delete hotel.db."
        )

        return

    st.caption(
        f"Reporting period: {start_date.strftime('%d %b %Y')} "
        f"to {end_date.strftime('%d %b %Y')}"
    )

    # --------------------------------------------------------
    # KPI CARDS
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Hotel Performance Indicators</div>',
        unsafe_allow_html=True
    )

    row1 = st.columns(4)

    metrics1 = [
        ("TOTAL ROOMS", data["rooms"], "Registered room inventory"),
        ("OCCUPIED ROOMS", data["occupied"],
         f'{data["occupancy_rate"]:.1f}% current occupancy'),
        ("COLLECTED REVENUE", f'₹{data["revenue"]:,.0f}',
         "Completed payments in selected period"),
        ("TOTAL BOOKINGS", data["bookings"],
         "Reservations created in selected period")
    ]

    for col, (label, value, note) in zip(row1, metrics1):
        with col:
            metric_card(label, value, note)

    st.write("")

    row2 = st.columns(4)

    metrics2 = [
        ("AVAILABLE ROOMS", data["available"], "Current room inventory"),
        ("MAINTENANCE ROOMS", data["maintenance"], "Rooms currently blocked"),
        ("AVERAGE DAILY RATE", f'₹{data["adr"]:,.0f}',
         "ADR from completed stays"),
        ("REVPAR", f'₹{data["revpar"]:,.0f}',
         "Revenue per available room night")
    ]

    for col, (label, value, note) in zip(row2, metrics2):
        with col:
            metric_card(label, value, note)

    # --------------------------------------------------------
    # REVENUE AND BOOKING SOURCES
    # --------------------------------------------------------

    st.markdown("---")

    left, right = st.columns([1.7, 1])

    with left:

        st.markdown(
            '<div class="section-title">Collected Revenue Trend</div>',
            unsafe_allow_html=True
        )

        trend = data["revenue_trend"]

        if trend.empty:

            st.info("No completed payments in this reporting period.")

        else:

            fig = px.area(
                trend,
                x="Date",
                y="Revenue",
                markers=True
            )

            fig.update_traces(
                line_color="#2563EB",
                fillcolor="rgba(37,99,235,0.15)"
            )

            fig.update_layout(
                height=330,
                margin=dict(l=10, r=10, t=20, b=10),
                plot_bgcolor="white",
                paper_bgcolor="white",
                xaxis_title="Payment Date",
                yaxis_title="Collected Revenue (₹)",
                showlegend=False
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    with right:

        st.markdown(
            '<div class="section-title">Booking Sources</div>',
            unsafe_allow_html=True
        )

        sources = data["sources"]

        if sources.empty:

            st.info("No bookings found in this reporting period.")

        else:

            fig = px.pie(
                sources,
                names="booking_source",
                values="Bookings",
                hole=0.58
            )

            fig.update_layout(
                height=330,
                margin=dict(l=5, r=5, t=20, b=5),
                paper_bgcolor="white",
                legend_title_text="Source"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

    # --------------------------------------------------------
    # ROOM OCCUPANCY
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Room Occupancy Analysis</div>',
        unsafe_allow_html=True
    )

    room_col, type_col = st.columns([1, 1.5])

    with room_col:

        fig = go.Figure(go.Pie(
            labels=["Occupied", "Available", "Maintenance"],
            values=[
                data["occupied"],
                data["available"],
                data["maintenance"]
            ],
            hole=0.7,
            marker=dict(
                colors=["#2563EB", "#0D9488", "#F59E0B"]
            ),
            textinfo="label+value"
        ))

        fig.update_layout(
            height=300,
            showlegend=False,
            annotations=[dict(
                text=f'{data["occupancy_rate"]:.1f}%<br>Occupied',
                x=0.5,
                y=0.5,
                font_size=19,
                showarrow=False
            )],
            margin=dict(l=5, r=5, t=10, b=10),
            paper_bgcolor="white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with type_col:

        st.markdown("#### Occupancy by Room Type")

        st.dataframe(
            data["room_types"],
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            "Occupancy above is based on current room inventory status."
        )

    # --------------------------------------------------------
    # BOOKING SUMMARY
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Reservation Summary</div>',
        unsafe_allow_html=True
    )

    b1, b2, b3, b4 = st.columns(4)

    with b1:
        metric_card(
            "PERIOD BOOKINGS",
            data["bookings"],
            "Created during selected period"
        )

    with b2:
        metric_card(
            "ACTIVE / COMPLETED",
            data["active_bookings"],
            "Non-cancelled reservations"
        )

    with b3:
        metric_card(
            "CANCELLED BOOKINGS",
            data["cancelled"],
            "Cancelled during selected period"
        )

    with b4:
        metric_card(
            "NEW GUEST RECORDS",
            data["guests"],
            "Guest profiles created in period"
        )

    # --------------------------------------------------------
    # FINANCIAL SNAPSHOT
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Financial Snapshot</div>',
        unsafe_allow_html=True
    )

    f1, f2 = st.columns(2)

    with f1:
        metric_card(
            "COLLECTED PAYMENTS",
            f'₹{data["revenue"]:,.2f}',
            "Completed payments in selected period"
        )

    with f2:
        metric_card(
            "OUTSTANDING BALANCE",
            f'₹{data["outstanding"]:,.2f}',
            "Unpaid balance on bookings created in period"
        )

    # --------------------------------------------------------
    # RECENT BOOKINGS
    # --------------------------------------------------------

    st.markdown("---")

    st.markdown(
        '<div class="section-title">Recent Reservations</div>',
        unsafe_allow_html=True
    )

    if data["recent"].empty:

        st.info("No reservations are available.")

    else:

        st.dataframe(
            data["recent"],
            use_container_width=True,
            hide_index=True
        )

    # --------------------------------------------------------
    # RECENT PAYMENTS
    # --------------------------------------------------------

    st.markdown(
        '<div class="section-title">Recent Payment Transactions</div>',
        unsafe_allow_html=True
    )

    recent_payments = data["recent_payments"]

    if recent_payments.empty:

        st.info("No completed payments in the selected period.")

    else:

        display_payments = recent_payments[[
            "payment_id",
            "booking_id",
            "amount",
            "payment_method",
            "paid_at"
        ]].copy()

        display_payments = display_payments.rename(columns={
            "payment_id": "Payment ID",
            "booking_id": "Booking ID",
            "amount": "Amount (₹)",
            "payment_method": "Payment Method",
            "paid_at": "Payment Date"
        })

        st.dataframe(
            display_payments,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "StayWise | Database-connected executive dashboard"
    )


# ============================================================
# 9. APPLICATION NAVIGATION
# ============================================================

if page == "Dashboard":

    render_dashboard()


elif page == "Room Management":

    from room_ui import render_room_page
    render_room_page()


elif page == "Booking Management":

    from booking_ui import render_booking_page
    render_booking_page()


elif page == "Guest Management":

    from guest_ui import render_guest_page
    render_guest_page()


elif page == "Billing & Payments":

    from financial_ui import render_financial_page
    render_financial_page()


elif page == "AI Analytics":
    from ai_analytics_ui import render_ai_analytics_page

    render_ai_analytics_page()

    st.markdown(
        '<div class="main-title">AI Analytics Center</div>',
        unsafe_allow_html=True
    )

    st.info(
        "The AI forecasting and intelligent pricing module "
        "will be developed in the next stage."
    )
