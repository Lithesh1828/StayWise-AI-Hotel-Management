
import streamlit as st
import pandas as pd

from datetime import datetime
from io import BytesIO

from database.db_setup import get_connection


# =====================================================
# CONFIGURATION
# =====================================================

PAYMENT_METHODS = [
    "UPI",
    "Cash",
    "Card",
    "Bank Transfer"
]


# =====================================================
# PREMIUM FINANCIAL MANAGEMENT THEME
# =====================================================

def apply_finance_theme():

    st.markdown(
        """
        <style>

        /* ---------------------------------
           PAGE BACKGROUND
        --------------------------------- */

        [data-testid="stAppViewContainer"] {
            background: linear-gradient(
                135deg,
                #F0F7FF 0%,
                #F8FAFF 55%,
                #F0FDFA 100%
            ) !important;
        }

        [data-testid="stMain"] {
            background: transparent !important;
        }

        /* ---------------------------------
           MAIN TITLE
        --------------------------------- */

        .finance-title {
            color: #2563EB !important;
            -webkit-text-fill-color: #2563EB !important;
            font-size: 34px !important;
            font-weight: 850 !important;
            letter-spacing: -0.8px;
            margin-bottom: 5px;
        }

        .finance-subtitle {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            font-size: 15px !important;
            font-weight: 500 !important;
            margin-bottom: 25px;
        }

        /* ---------------------------------
           SECTION HEADINGS
        --------------------------------- */

        [data-testid="stMain"] h1,
        [data-testid="stMain"] h2 {
            color: #0F766E !important;
            -webkit-text-fill-color: #0F766E !important;
            font-weight: 800 !important;
            opacity: 1 !important;
        }

        [data-testid="stMain"] h3 {
            color: #7C3AED !important;
            -webkit-text-fill-color: #7C3AED !important;
            font-weight: 750 !important;
            opacity: 1 !important;
        }

        [data-testid="stMain"] h4 {
            color: #2563EB !important;
            -webkit-text-fill-color: #2563EB !important;
            font-weight: 700 !important;
            opacity: 1 !important;
        }

        /* ---------------------------------
           GENERAL TEXT
        --------------------------------- */

        [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,
        [data-testid="stMain"] [data-testid="stMarkdownContainer"] li {
            color: #334E68 !important;
            -webkit-text-fill-color: #334E68 !important;
            opacity: 1 !important;
        }

        /* Bold text */

        [data-testid="stMain"] strong {
            color: #1E40AF !important;
            -webkit-text-fill-color: #1E40AF !important;
        }

        /* ---------------------------------
           FORM LABELS
        --------------------------------- */

        [data-testid="stMain"] [data-testid="stWidgetLabel"] p,
        [data-testid="stMain"] [data-testid="stWidgetLabel"] label {
            color: #315A83 !important;
            -webkit-text-fill-color: #315A83 !important;
            font-weight: 650 !important;
            opacity: 1 !important;
        }

        /* ---------------------------------
           INPUT FIELDS
        --------------------------------- */

        [data-testid="stMain"] input,
        [data-testid="stMain"] textarea {
            color: #1E3A5F !important;
            -webkit-text-fill-color: #1E3A5F !important;
        }

        [data-testid="stMain"] input::placeholder,
        [data-testid="stMain"] textarea::placeholder {
            color: #94A3B8 !important;
            -webkit-text-fill-color: #94A3B8 !important;
        }

        /* ---------------------------------
           TABS
        --------------------------------- */

        [data-testid="stMain"] button[data-baseweb="tab"] p {
            color: #526B85 !important;
            -webkit-text-fill-color: #526B85 !important;
            font-weight: 650 !important;
        }

        [data-testid="stMain"] button[data-baseweb="tab"][aria-selected="true"] p {
            color: #2563EB !important;
            -webkit-text-fill-color: #2563EB !important;
            font-weight: 800 !important;
        }

        [data-testid="stMain"] button[data-baseweb="tab"][aria-selected="true"] {
            border-bottom-color: #2563EB !important;
        }

        /* ---------------------------------
           METRIC CARDS
        --------------------------------- */

        [data-testid="stMetric"] {
            background: linear-gradient(
                135deg,
                #FFFFFF,
                #EFF6FF
            ) !important;

            border: 1px solid #D8E7FA !important;
            border-radius: 15px !important;
            padding: 18px !important;
            box-shadow: 0 5px 16px rgba(37,99,235,0.06);
        }

        [data-testid="stMetricLabel"] p {
            color: #64748B !important;
            -webkit-text-fill-color: #64748B !important;
            font-weight: 650 !important;
        }

        [data-testid="stMetricValue"] {
            color: #2563EB !important;
            -webkit-text-fill-color: #2563EB !important;
            font-weight: 850 !important;
        }

        /* ---------------------------------
           BUTTONS
        --------------------------------- */

        [data-testid="stMain"] button[kind="primary"],
        [data-testid="stMain"] button[kind="secondaryFormSubmit"] {
            background: linear-gradient(
                90deg,
                #0D9488,
                #2563EB
            ) !important;

            color: #FFFFFF !important;
            border: none !important;
            border-radius: 9px !important;
            font-weight: 700 !important;
        }

        [data-testid="stMain"] button[kind="primary"] p,
        [data-testid="stMain"] button[kind="secondaryFormSubmit"] p {
            color: #FFFFFF !important;
            -webkit-text-fill-color: #FFFFFF !important;
        }

        /* ---------------------------------
           DATAFRAME
        --------------------------------- */

        [data-testid="stMain"] [data-testid="stDataFrame"] {
            border: 1px solid #DCE7F5 !important;
            border-radius: 12px !important;
            overflow: hidden !important;
        }

        /* ---------------------------------
           CAPTIONS
        --------------------------------- */

        [data-testid="stMain"] [data-testid="stCaptionContainer"] p {
            color: #718096 !important;
            -webkit-text-fill-color: #718096 !important;
        }

        /* ---------------------------------
           DIVIDERS
        --------------------------------- */

        [data-testid="stMain"] hr {
            border-color: #CBDDF1 !important;
        }

        /* ---------------------------------
           SUCCESS / WARNING / ERROR
        --------------------------------- */

        [data-testid="stMain"] [data-testid="stAlert"] {
            border-radius: 10px !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )


# =====================================================
# DATABASE OPERATIONS
# =====================================================

def load_financial_data():

    connection = get_connection()

    try:

        bookings_query = """
            SELECT
                b.booking_id,
                b.guest_id,
                g.full_name,
                g.email,
                b.room_id,
                r.room_type,
                b.check_in_date,
                b.check_out_date,
                b.booking_source,
                b.status AS booking_status,
                b.total_amount

            FROM bookings b

            JOIN guests g
                ON b.guest_id = g.guest_id

            JOIN rooms r
                ON b.room_id = r.room_id

            ORDER BY b.booking_id DESC
        """

        payments_query = """
            SELECT
                payment_id,
                booking_id,
                amount,
                payment_method,
                payment_status,
                paid_at

            FROM payments

            ORDER BY payment_id DESC
        """

        bookings = pd.read_sql_query(
            bookings_query,
            connection
        )

        payments = pd.read_sql_query(
            payments_query,
            connection
        )

        return bookings, payments

    finally:
        connection.close()


# =====================================================
# FINANCIAL CALCULATIONS
# =====================================================

def calculate_financial_summary(bookings, payments):

    if payments.empty:

        completed_payments = payments.copy()

    else:

        completed_payments = payments[
            payments["payment_status"] == "Completed"
        ].copy()

    collected = (
        float(completed_payments["amount"].sum())
        if not completed_payments.empty
        else 0
    )

    valid_statuses = [
        "Pending",
        "Confirmed",
        "Checked-in",
        "Checked-out"
    ]

    active_bookings = bookings[
        bookings["booking_status"].isin(valid_statuses)
    ].copy()

    booking_value = float(
        active_bookings["total_amount"].sum()
    )

    if not completed_payments.empty:

        paid_by_booking = (
            completed_payments
            .groupby("booking_id")["amount"]
            .sum()
            .to_dict()
        )

    else:

        paid_by_booking = {}

    active_bookings["paid_amount"] = (
        active_bookings["booking_id"]
        .map(paid_by_booking)
        .fillna(0)
    )

    active_bookings["balance"] = (
        active_bookings["total_amount"]
        - active_bookings["paid_amount"]
    ).clip(lower=0)

    outstanding = float(
        active_bookings["balance"].sum()
    )

    return (
        booking_value,
        collected,
        outstanding,
        active_bookings
    )


# =====================================================
# RECORD PAYMENT
# =====================================================

def record_payment(booking_id, amount, payment_method):

    if amount <= 0:

        raise ValueError(
            "Payment amount must be greater than zero."
        )

    connection = get_connection()

    try:

        connection.execute("BEGIN IMMEDIATE")

        booking = connection.execute(
            """
            SELECT
                booking_id,
                total_amount,
                status

            FROM bookings

            WHERE booking_id = ?
            """,
            (booking_id,)
        ).fetchone()

        if booking is None:

            raise ValueError(
                "Booking does not exist."
            )

        if booking["status"] == "Cancelled":

            raise ValueError(
                "Cannot record payment for a cancelled booking."
            )

        paid_row = connection.execute(
            """
            SELECT
                COALESCE(SUM(amount), 0) AS paid_amount

            FROM payments

            WHERE booking_id = ?
              AND payment_status = 'Completed'
            """,
            (booking_id,)
        ).fetchone()

        paid_amount = float(
            paid_row["paid_amount"]
        )

        total_amount = float(
            booking["total_amount"]
        )

        balance = total_amount - paid_amount

        if balance <= 0.001:

            raise ValueError(
                "This booking is already fully paid."
            )

        if amount > balance + 0.001:

            raise ValueError(
                f"Payment exceeds the outstanding balance "
                f"of ₹{balance:,.2f}."
            )

        cursor = connection.execute(
            """
            INSERT INTO payments (
                booking_id,
                amount,
                payment_method,
                payment_status,
                paid_at
            )

            VALUES (?, ?, ?, 'Completed', ?)
            """,
            (
                booking_id,
                amount,
                payment_method,
                datetime.now().isoformat(
                    timespec="seconds"
                )
            )
        )

        payment_id = cursor.lastrowid

        connection.commit()

        return payment_id

    except Exception:

        connection.rollback()
        raise

    finally:

        connection.close()


# =====================================================
# PDF INVOICE SUMMARY
# =====================================================

def generate_invoice_pdf(booking, paid_amount, balance):

    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.platypus import (
        SimpleDocTemplate,
        Paragraph,
        Spacer,
        Table,
        TableStyle
    )

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    story = []

    story.append(
        Paragraph(
            "GRAND STAY HOTEL",
            styles["Title"]
        )
    )

    story.append(
        Paragraph(
            "Visakhapatnam | Booking Payment Summary",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 25))

    invoice_number = (
        f"INV-{int(booking['booking_id']):05d}"
    )

    story.append(
        Paragraph(
            f"<b>Invoice Reference:</b> {invoice_number}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> "
            f"{datetime.now().strftime('%d-%m-%Y %H:%M')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    details = [
        ["Guest", str(booking["full_name"])],
        ["Booking ID", str(booking["booking_id"])],
        [
            "Room",
            f"{booking['room_id']} ({booking['room_type']})"
        ],
        ["Check-in", str(booking["check_in_date"])],
        ["Check-out", str(booking["check_out_date"])],
        ["Booking Source", str(booking["booking_source"])]
    ]

    details_table = Table(
        details,
        colWidths=[140, 330]
    )

    details_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (0, -1),
                colors.HexColor("#EAF2FF")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, -1),
                colors.HexColor("#1E3A5F")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#CBD5E1")
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                10
            )
        ])
    )

    story.append(details_table)
    story.append(Spacer(1, 25))

    financial_rows = [
        ["Description", "Amount"],
        [
            "Booking Total",
            f"INR {float(booking['total_amount']):,.2f}"
        ],
        [
            "Payments Recorded",
            f"INR {paid_amount:,.2f}"
        ],
        [
            "Outstanding Balance",
            f"INR {balance:,.2f}"
        ]
    ]

    financial_table = Table(
        financial_rows,
        colWidths=[300, 170]
    )

    financial_table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#2563EB")
            ),
            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),
            (
                "TEXTCOLOR",
                (0, 1),
                (-1, -1),
                colors.HexColor("#1E3A5F")
            ),
            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#CBD5E1")
            ),
            (
                "PADDING",
                (0, 0),
                (-1, -1),
                11
            ),
            (
                "ALIGN",
                (1, 1),
                (1, -1),
                "RIGHT"
            ),
            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            )
        ])
    )

    story.append(financial_table)
    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "This document is a booking and payment summary, "
            "not a GST tax invoice.",
            styles["Italic"]
        )
    )

    document.build(story)

    buffer.seek(0)

    return buffer.getvalue()


# =====================================================
# MAIN FINANCIAL MANAGEMENT PAGE
# =====================================================

def render_financial_page():

    apply_finance_theme()

    # ---------------------------------------------
    # PAGE HEADER
    # ---------------------------------------------

    st.markdown(
        """
        <div class="finance-title">
            Financial Management
        </div>

        <div class="finance-subtitle">
            Enterprise Financial Control Centre |
            Payment Tracking | Revenue Intelligence
        </div>
        """,
        unsafe_allow_html=True
    )

    bookings, payments = load_financial_data()

    (
        booking_value,
        collected,
        outstanding,
        active_bookings
    ) = calculate_financial_summary(
        bookings,
        payments
    )

    # ---------------------------------------------
    # FINANCIAL KPI CARDS
    # ---------------------------------------------

    st.markdown("## Financial Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Booking Value",
        f"₹{booking_value:,.0f}",
        help="Value of non-cancelled bookings."
    )

    col2.metric(
        "Collected Payments",
        f"₹{collected:,.0f}",
        help="Sum of completed payment records."
    )

    col3.metric(
        "Outstanding Balance",
        f"₹{outstanding:,.0f}",
        help="Remaining balance on non-cancelled bookings."
    )

    st.caption(
        "Booking value, collected payments and outstanding "
        "balances are separate financial measures."
    )

    st.divider()

    # ---------------------------------------------
    # NAVIGATION TABS
    # ---------------------------------------------

    payment_tab, balance_tab, invoice_tab, report_tab = (
        st.tabs([
            "💳 Record Payment",
            "📊 Outstanding Balances",
            "📄 Invoice Summary",
            "📈 Financial Reports"
        ])
    )

    # =================================================
    # TAB 1: PAYMENT MANAGEMENT
    # =================================================

    with payment_tab:

        st.markdown("## Payment Processing")

        st.write(
            "Record a payment against an existing hotel reservation."
        )

        if active_bookings.empty:

            st.info(
                "No non-cancelled bookings are available."
            )

        else:

            booking_options = {}

            for row in active_bookings.itertuples():

                balance = float(row.balance)

                if balance > 0.001:

                    label = (
                        f"Booking #{row.booking_id} | "
                        f"{row.full_name} | "
                        f"Balance ₹{balance:,.2f}"
                    )

                    booking_options[label] = row.booking_id

            if not booking_options:

                st.success(
                    "All non-cancelled bookings are fully paid."
                )

            else:

                selected_label = st.selectbox(
                    "Select Reservation",
                    list(booking_options.keys())
                )

                selected_id = booking_options[selected_label]

                selected_booking = active_bookings[
                    active_bookings["booking_id"] == selected_id
                ].iloc[0]

                current_balance = float(
                    selected_booking["balance"]
                )

                # Booking details

                st.markdown("### Reservation Details")

                a, b, c = st.columns(3)

                a.metric(
                    "Guest",
                    selected_booking["full_name"]
                )

                b.metric(
                    "Booking Amount",
                    f"₹{selected_booking['total_amount']:,.0f}"
                )

                c.metric(
                    "Outstanding",
                    f"₹{current_balance:,.0f}"
                )

                st.markdown("### Payment Information")

                with st.form("record_payment_form"):

                    amount = st.number_input(
                        "Payment Amount (₹)",
                        min_value=0.01,
                        max_value=current_balance,
                        value=min(current_balance, 1000.0),
                        step=100.0
                    )

                    method = st.selectbox(
                        "Payment Method",
                        PAYMENT_METHODS
                    )

                    submitted = st.form_submit_button(
                        "Confirm & Record Payment",
                        use_container_width=True
                    )

                    if submitted:

                        try:

                            payment_id = record_payment(
                                selected_id,
                                amount,
                                method
                            )

                            st.success(
                                f"Payment successfully recorded. "
                                f"Transaction ID: {payment_id}"
                            )

                            st.rerun()

                        except Exception as error:

                            st.error(
                                f"Payment failed: {error}"
                            )

    # =================================================
    # TAB 2: OUTSTANDING BALANCES
    # =================================================

    with balance_tab:

        st.markdown("## Receivables Management")

        st.write(
            "Review bookings that still have outstanding balances."
        )

        unpaid = active_bookings[
            active_bookings["balance"] > 0.001
        ].copy()

        if unpaid.empty:

            st.success(
                "No outstanding booking balances."
            )

        else:

            display = unpaid[
                [
                    "booking_id",
                    "full_name",
                    "room_id",
                    "total_amount",
                    "paid_amount",
                    "balance",
                    "booking_status"
                ]
            ].copy()

            display.columns = [
                "Booking ID",
                "Guest Name",
                "Room",
                "Booking Total",
                "Paid",
                "Outstanding",
                "Booking Status"
            ]

            st.dataframe(
                display,
                use_container_width=True,
                hide_index=True
            )

            st.metric(
                "Total Receivables",
                f"₹{unpaid['balance'].sum():,.2f}"
            )

    # =================================================
    # TAB 3: INVOICE SUMMARY
    # =================================================

    with invoice_tab:

        st.markdown("## Booking Invoice Summary")

        if bookings.empty:

            st.info(
                "No bookings available."
            )

        else:

            invoice_options = {
                (
                    f"Booking #{row.booking_id} — "
                    f"{row.full_name}"
                ): row.booking_id

                for row in bookings.itertuples()
            }

            selected_invoice = st.selectbox(
                "Select Reservation",
                list(invoice_options.keys()),
                key="invoice_booking"
            )

            invoice_id = invoice_options[selected_invoice]

            booking = bookings[
                bookings["booking_id"] == invoice_id
            ].iloc[0]

            payment_total = 0.0

            if not payments.empty:

                booking_payments = payments[
                    (payments["booking_id"] == invoice_id)
                    &
                    (
                        payments["payment_status"]
                        == "Completed"
                    )
                ]

                payment_total = float(
                    booking_payments["amount"].sum()
                )

            balance = max(
                float(booking["total_amount"]) - payment_total,
                0
            )

            st.markdown("### Invoice Details")

            st.write(
                f"**Guest:** {booking['full_name']}"
            )

            st.write(
                f"**Room:** {booking['room_id']} "
                f"({booking['room_type']})"
            )

            st.write(
                f"**Booking ID:** {booking['booking_id']}"
            )

            x, y, z = st.columns(3)

            x.metric(
                "Booking Total",
                f"₹{booking['total_amount']:,.0f}"
            )

            y.metric(
                "Paid",
                f"₹{payment_total:,.0f}"
            )

            z.metric(
                "Balance",
                f"₹{balance:,.0f}"
            )

            invoice_pdf = generate_invoice_pdf(
                booking,
                payment_total,
                balance
            )

            st.download_button(
                "⬇ Download Invoice Summary PDF",
                data=invoice_pdf,
                file_name=(
                    f"booking_invoice_{invoice_id}.pdf"
                ),
                mime="application/pdf",
                use_container_width=True
            )

    # =================================================
    # TAB 4: FINANCIAL REPORTS
    # =================================================

    with report_tab:

        st.markdown("## Financial Performance Analytics")

        if payments.empty:

            st.info(
                "No payment transactions available yet."
            )

        else:

            completed_payments = payments[
                payments["payment_status"] == "Completed"
            ].copy()

            if completed_payments.empty:

                st.info(
                    "No completed payments available."
                )

            else:

                st.markdown("### Payment Method Distribution")

                method_summary = (
                    completed_payments
                    .groupby("payment_method")["amount"]
                    .sum()
                    .sort_values(ascending=False)
                )

                st.bar_chart(
                    method_summary,
                    color="#0D9488"
                )

                st.markdown("### Transaction History")

                st.dataframe(
                    completed_payments,
                    use_container_width=True,
                    hide_index=True
                )

                csv_data = completed_payments.to_csv(
                    index=False
                ).encode("utf-8")

                st.download_button(
                    "⬇ Export Payment Records CSV",
                    data=csv_data,
                    file_name="hotel_payment_records.csv",
                    mime="text/csv"
                )

