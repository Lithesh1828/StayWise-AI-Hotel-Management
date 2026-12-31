
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from datetime import date, timedelta
from sklearn.linear_model import LinearRegression

from database.db_setup import get_connection


# ============================================================
# 1. PAGE THEME
# ============================================================

def apply_ai_theme():

    st.markdown("""
    <style>
        .ai-title {
            color: #2563EB;
            font-size: 32px;
            font-weight: 800;
            margin-bottom: 4px;
        }

        .ai-subtitle {
            color: #64748B;
            font-size: 14px;
            margin-bottom: 24px;
        }

        .ai-card {
            background: #FFFFFF;
            border: 1px solid #D8E7FA;
            border-radius: 14px;
            padding: 18px;
            min-height: 115px;
            box-shadow: 0 3px 12px rgba(37,99,235,0.05);
        }

        .ai-label {
            color: #64748B;
            font-size: 12px;
            font-weight: 700;
        }

        .ai-value {
            color: #1D4ED8;
            font-size: 25px;
            font-weight: 800;
            margin-top: 8px;
        }

        .ai-note {
            color: #0F766E;
            font-size: 12px;
            margin-top: 5px;
        }

        .ai-section {
            color: #0F766E;
            font-size: 20px;
            font-weight: 750;
            margin-top: 20px;
            margin-bottom: 12px;
        }
    </style>
    """, unsafe_allow_html=True)


def ai_metric(label, value, note):

    st.markdown(f"""
        <div class="ai-card">
            <div class="ai-label">{label}</div>
            <div class="ai-value">{value}</div>
            <div class="ai-note">{note}</div>
        </div>
    """, unsafe_allow_html=True)


# ============================================================
# 2. LOAD DATABASE DATA
# ============================================================

def load_ai_data():

    connection = get_connection()

    try:

        bookings = pd.read_sql_query("""
            SELECT
                booking_id,
                room_id,
                check_in_date,
                check_out_date,
                status,
                total_amount,
                created_at
            FROM bookings
            ORDER BY created_at
        """, connection)

        rooms = pd.read_sql_query("""
            SELECT
                room_id,
                room_type,
                price_per_night,
                status
            FROM rooms
            ORDER BY room_id
        """, connection)

        payments = pd.read_sql_query("""
            SELECT
                payment_id,
                booking_id,
                amount,
                payment_status,
                paid_at
            FROM payments
            ORDER BY paid_at
        """, connection)

        return bookings, rooms, payments

    finally:
        connection.close()


# ============================================================
# 3. PREPARE BOOKING DATA
# ============================================================

def prepare_ai_data(bookings, rooms, payments):

    date_columns = [
        "check_in_date",
        "check_out_date",
        "created_at"
    ]

    for column in date_columns:

        bookings[column] = pd.to_datetime(
            bookings[column],
            errors="coerce"
        )

    payments["paid_at"] = pd.to_datetime(
        payments["paid_at"],
        errors="coerce"
    )

    payments["amount"] = pd.to_numeric(
        payments["amount"],
        errors="coerce"
    ).fillna(0)

    bookings["total_amount"] = pd.to_numeric(
        bookings["total_amount"],
        errors="coerce"
    ).fillna(0)

    return bookings, rooms, payments


# ============================================================
# 4. DAILY BOOKING DEMAND
# ============================================================

def calculate_daily_demand(bookings):

    valid_bookings = bookings[
        bookings["created_at"].notna()
        & bookings["status"].isin([
            "Pending",
            "Confirmed",
            "Checked-in",
            "Checked-out"
        ])
    ].copy()

    if valid_bookings.empty:

        return pd.DataFrame(
            columns=["Date", "Bookings"]
        )

    valid_bookings["Date"] = (
        valid_bookings["created_at"].dt.date
    )

    daily = (
        valid_bookings
        .groupby("Date")
        .size()
        .reset_index(name="Bookings")
    )

    daily["Date"] = pd.to_datetime(daily["Date"])

    # Include days without bookings as zero-demand days.
    full_dates = pd.date_range(
        daily["Date"].min(),
        date.today(),
        freq="D"
    )

    daily = (
        daily.set_index("Date")
        .reindex(full_dates, fill_value=0)
        .rename_axis("Date")
        .reset_index()
    )

    return daily


# ============================================================
# 5. SEVEN-DAY DEMAND FORECAST
# ============================================================

def forecast_booking_demand(daily_data):

    if len(daily_data) < 7:

        return None, (
            "At least seven days of booking history are required "
            "to create this forecast."
        )

    if daily_data["Bookings"].sum() == 0:

        return None, "There are no historical bookings to analyse."

    training_data = daily_data.copy()

    training_data["Day_Number"] = np.arange(
        len(training_data)
    )

    X = training_data[["Day_Number"]]
    y = training_data["Bookings"]

    model = LinearRegression()

    model.fit(X, y)

    future_days = np.arange(
        len(training_data),
        len(training_data) + 7
    ).reshape(-1, 1)

    predictions = model.predict(future_days)

    predictions = np.maximum(
        predictions,
        0
    )

    future_dates = pd.date_range(
        date.today() + timedelta(days=1),
        periods=7
    )

    forecast = pd.DataFrame({
        "Date": future_dates,
        "Forecast Bookings": np.round(
            predictions,
            1
        )
    })

    return forecast, None


# ============================================================
# 6. ROOM DEMAND AND PRICING RECOMMENDATIONS
# ============================================================

def calculate_pricing_recommendations(bookings, rooms):

    today = date.today()

    planning_start = today
    planning_end = today + timedelta(days=30)

    active_bookings = bookings[
        bookings["status"].isin([
            "Pending",
            "Confirmed",
            "Checked-in"
        ])
    ].copy()

    room_results = []

    total_planning_days = 30

    for room_type in rooms["room_type"].dropna().unique():

        room_group = rooms[
            rooms["room_type"] == room_type
        ]

        room_ids = room_group["room_id"].tolist()

        number_of_rooms = len(room_ids)

        if number_of_rooms == 0:
            continue

        booked_room_nights = 0

        for _, booking in active_bookings.iterrows():

            if booking["room_id"] not in room_ids:
                continue

            check_in = booking["check_in_date"]
            check_out = booking["check_out_date"]

            if pd.isna(check_in) or pd.isna(check_out):
                continue

            overlap_start = max(
                check_in.date(),
                planning_start
            )

            overlap_end = min(
                check_out.date(),
                planning_end
            )

            overlap_days = max(
                (overlap_end - overlap_start).days,
                0
            )

            booked_room_nights += overlap_days

        available_room_nights = (
            number_of_rooms * total_planning_days
        )

        demand_rate = (
            booked_room_nights / available_room_nights * 100
            if available_room_nights else 0
        )

        current_price = float(
            room_group["price_per_night"].mean()
        )

        if demand_rate >= 70:

            adjustment = 10
            recommendation = "Increase price"
            explanation = "High upcoming room demand"

        elif demand_rate >= 40:

            adjustment = 5
            recommendation = "Slight price increase"
            explanation = "Moderate-to-high upcoming demand"

        elif demand_rate < 20:

            adjustment = -5
            recommendation = "Consider a discount"
            explanation = "Low upcoming room demand"

        else:

            adjustment = 0
            recommendation = "Maintain current price"
            explanation = "Demand is within the normal range"

        recommended_price = (
            current_price * (1 + adjustment / 100)
        )

        room_results.append({

            "Room Type": room_type,

            "Rooms": number_of_rooms,

            "Booked Room Nights": booked_room_nights,

            "30-Day Demand (%)": round(demand_rate, 1),

            "Current Price (₹)": round(current_price, 2),

            "Recommended Price (₹)": round(
                recommended_price, 2
            ),

            "Adjustment (%)": adjustment,

            "Recommendation": recommendation,

            "Reason": explanation

        })

    return pd.DataFrame(room_results)


# ============================================================
# 7. AI ANALYTICS PAGE
# ============================================================

def render_ai_analytics_page():

    apply_ai_theme()

    st.markdown(
        '<div class="ai-title">AI Analytics Center</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="ai-subtitle">'
        'Demand forecasting, intelligent pricing and '
        'data-driven hotel business insights'
        '</div>',
        unsafe_allow_html=True
    )

    try:

        bookings, rooms, payments = load_ai_data()

        bookings, rooms, payments = prepare_ai_data(
            bookings,
            rooms,
            payments
        )

    except Exception as error:

        st.error(f"Unable to load AI analytics data: {error}")
        return

    # --------------------------------------------------------
    # OVERVIEW METRICS
    # --------------------------------------------------------

    total_bookings = len(bookings)

    completed_payments = payments[
        payments["payment_status"]
        .astype(str)
        .str.strip()
        .str.casefold()
        .eq("completed")
    ]

    total_revenue = float(
        completed_payments["amount"].sum()
    )

    daily_demand = calculate_daily_demand(bookings)

    average_daily_bookings = (
        daily_demand["Bookings"].mean()
        if not daily_demand.empty else 0
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:

        ai_metric(
            "TOTAL BOOKINGS",
            total_bookings,
            "All recorded reservations"
        )

    with c2:

        ai_metric(
            "COLLECTED REVENUE",
            f"₹{total_revenue:,.0f}",
            "Completed payment transactions"
        )

    with c3:

        ai_metric(
            "AVERAGE DAILY BOOKINGS",
            f"{average_daily_bookings:.1f}",
            "Historical daily average"
        )

    with c4:

        ai_metric(
            "ROOM INVENTORY",
            len(rooms),
            "Registered hotel rooms"
        )

    # --------------------------------------------------------
    # ANALYTICS TABS
    # --------------------------------------------------------

    forecast_tab, pricing_tab, insights_tab = st.tabs([
        "Demand Forecasting",
        "Intelligent Pricing",
        "Business Insights"
    ])

    # ========================================================
    # TAB 1: DEMAND FORECASTING
    # ========================================================

    with forecast_tab:

        st.markdown(
            '<div class="ai-section">Seven-Day Booking Forecast</div>',
            unsafe_allow_html=True
        )

        st.write(
            "The forecasting model analyses historical booking "
            "creation activity and estimates booking demand "
            "for the next seven days."
        )

        if daily_demand.empty:

            st.warning(
                "No booking history is available for forecasting."
            )

        else:

            historical_chart = px.bar(
                daily_demand.tail(30),
                x="Date",
                y="Bookings",
                title="Historical Daily Booking Activity",
                labels={
                    "Bookings": "Number of Bookings",
                    "Date": "Date"
                }
            )

            historical_chart.update_layout(
                height=350,
                plot_bgcolor="white",
                paper_bgcolor="white"
            )

            st.plotly_chart(
                historical_chart,
                use_container_width=True
            )

            forecast, warning = forecast_booking_demand(
                daily_demand
            )

            if warning:

                st.warning(warning)

            else:

                st.markdown(
                    '<div class="ai-section">'
                    'Predicted Booking Demand'
                    '</div>',
                    unsafe_allow_html=True
                )

                forecast_chart = px.line(
                    forecast,
                    x="Date",
                    y="Forecast Bookings",
                    markers=True,
                    title="Expected Bookings for the Next Seven Days"
                )

                forecast_chart.update_traces(
                    line_color="#2563EB",
                    line_width=3
                )

                forecast_chart.update_layout(
                    height=350,
                    plot_bgcolor="white",
                    paper_bgcolor="white"
                )

                st.plotly_chart(
                    forecast_chart,
                    use_container_width=True
                )

                st.dataframe(
                    forecast,
                    use_container_width=True,
                    hide_index=True
                )

                st.caption(
                    "Method: Linear Regression using daily booking "
                    "counts. These are indicative estimates, not "
                    "guaranteed future bookings."
                )

    # ========================================================
    # TAB 2: INTELLIGENT PRICING
    # ========================================================

    with pricing_tab:

        st.markdown(
            '<div class="ai-section">'
            'Intelligent Room Pricing Recommendations'
            '</div>',
            unsafe_allow_html=True
        )

        st.write(
            "The pricing engine evaluates upcoming room demand "
            "over the next 30 days and provides indicative "
            "price recommendations by room type."
        )

        pricing_data = calculate_pricing_recommendations(
            bookings,
            rooms
        )

        if pricing_data.empty:

            st.warning(
                "Room inventory data is unavailable."
            )

        else:

            st.dataframe(
                pricing_data,
                use_container_width=True,
                hide_index=True
            )

            pricing_chart = px.bar(
                pricing_data,
                x="Room Type",
                y=[
                    "Current Price (₹)",
                    "Recommended Price (₹)"
                ],
                barmode="group",
                title="Current Price vs Recommended Price",
                labels={
                    "value": "Price (₹)",
                    "variable": "Price Category"
                }
            )

            pricing_chart.update_layout(
                height=380,
                plot_bgcolor="white",
                paper_bgcolor="white"
            )

            st.plotly_chart(
                pricing_chart,
                use_container_width=True
            )

            st.info(
                "Recommendations are rule-based estimates using "
                "30-day booked room-night demand. They do not "
                "automatically change actual room prices."
            )

    # ========================================================
    # TAB 3: BUSINESS INSIGHTS
    # ========================================================

    with insights_tab:

        st.markdown(
            '<div class="ai-section">Hotel Business Insights</div>',
            unsafe_allow_html=True
        )

        if not bookings.empty:

            status_summary = (
                bookings["status"]
                .value_counts()
                .reset_index()
            )

            status_summary.columns = [
                "Booking Status",
                "Number of Bookings"
            ]

            status_chart = px.pie(
                status_summary,
                names="Booking Status",
                values="Number of Bookings",
                hole=0.55,
                title="Booking Status Distribution"
            )

            status_chart.update_layout(
                height=350,
                paper_bgcolor="white"
            )

            st.plotly_chart(
                status_chart,
                use_container_width=True
            )

            st.markdown(
                '<div class="ai-section">'
                'Operational Recommendations'
                '</div>',
                unsafe_allow_html=True
            )

            cancelled_count = int(
                (bookings["status"] == "Cancelled").sum()
            )

            cancellation_rate = (
                cancelled_count / total_bookings * 100
                if total_bookings else 0
            )

            if cancellation_rate >= 20:

                st.warning(
                    f"Cancellation rate is {cancellation_rate:.1f}%. "
                    "Review cancellation reasons and reservation "
                    "confirmation procedures."
                )

            else:

                st.success(
                    f"Cancellation rate is {cancellation_rate:.1f}%. "
                    "Continue monitoring reservation cancellations."
                )

            if rooms["status"].eq("Maintenance").any():

                maintenance_count = int(
                    rooms["status"].eq("Maintenance").sum()
                )

                st.warning(
                    f"{maintenance_count} rooms are currently marked "
                    "for maintenance. Review their repair status."
                )

            else:

                st.success(
                    "No rooms are currently marked for maintenance."
                )

            if pricing_data is not None and not pricing_data.empty:

                high_demand = pricing_data[
                    pricing_data["30-Day Demand (%)"] >= 70
                ]

                if not high_demand.empty:

                    st.info(
                        "High demand detected for: "
                        + ", ".join(
                            high_demand["Room Type"].astype(str)
                        )
                    )

        else:

            st.info(
                "Business insights will appear after reservations "
                "are recorded."
            )

    st.markdown("---")

    st.caption(
        "StayWise AI | Intelligent Hotel Analytics Platform"
    )
