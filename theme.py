
import streamlit as st


def apply_global_theme():

    st.markdown(
        """
        <style>

        /* =====================================
           GLOBAL APPLICATION THEME
        ===================================== */

        :root {
            color-scheme: light;
        }

        .stApp {
            background: linear-gradient(
                135deg,
                #F0F7FF 0%,
                #F8FAFF 55%,
                #F0FDFA 100%
            );
        }

        [data-testid="stMain"] {
            background: transparent !important;
            color: #1E293B !important;
        }

        .block-container {
            padding-top: 2rem !important;
            padding-bottom: 3rem !important;
            max-width: 1500px;
        }


        /* =====================================
           MAIN PAGE HEADINGS
        ===================================== */

        .stApp [data-testid="stMain"] h1,
        .stApp [data-testid="stMain"] h2,
        .stApp [data-testid="stMain"] h3,
        .stApp [data-testid="stMain"] h4 {

            color: #17324D !important;
            -webkit-text-fill-color: #17324D !important;
            font-weight: 800 !important;
            letter-spacing: -0.4px;
        }

        .stApp [data-testid="stMain"] .main-title,
        .stApp [data-testid="stMain"] .booking-header,
        .stApp [data-testid="stMain"] .finance-title,
        .stApp [data-testid="stMain"] .guest-heading,
        .stApp [data-testid="stMain"] .room-title,
        .stApp [data-testid="stMain"] .ai-title {

            color: #2563EB !important;
            -webkit-text-fill-color: #2563EB !important;
            font-size: 32px !important;
            font-weight: 850 !important;
            line-height: 1.3 !important;
            letter-spacing: -0.7px !important;
            margin-bottom: 7px !important;
            opacity: 1 !important;
        }


        /* =====================================
           SECTION HEADINGS
        ===================================== */

        .stApp [data-testid="stMain"] .section-title,
        .stApp [data-testid="stMain"] .room-section,
        .stApp [data-testid="stMain"] .ai-section {

            color: #0F766E !important;
            -webkit-text-fill-color: #0F766E !important;
            font-size: 21px !important;
            font-weight: 800 !important;
            line-height: 1.4 !important;
            margin-top: 18px !important;
            margin-bottom: 13px !important;
            opacity: 1 !important;
        }


        /* =====================================
           SUBTITLES
        ===================================== */

        .stApp [data-testid="stMain"] .subtitle,
        .stApp [data-testid="stMain"] .booking-subtitle,
        .stApp [data-testid="stMain"] .finance-subtitle,
        .stApp [data-testid="stMain"] .guest-subheading,
        .stApp [data-testid="stMain"] .room-subtitle,
        .stApp [data-testid="stMain"] .ai-subtitle {

            color: #52647A !important;
            -webkit-text-fill-color: #52647A !important;
            font-size: 14px !important;
            line-height: 1.6 !important;
            margin-bottom: 22px !important;
            opacity: 1 !important;
        }


        /* =====================================
           GENERAL TEXT
        ===================================== */

        .stApp [data-testid="stMain"]
        [data-testid="stMarkdownContainer"] p,
        .stApp [data-testid="stMain"]
        [data-testid="stMarkdownContainer"] li {

            color: #334155;
            line-height: 1.6;
        }


        /* =====================================
           TABS
        ===================================== */

        .stApp [data-testid="stMain"]
        button[data-baseweb="tab"] {

            color: #475569 !important;
            font-weight: 650 !important;
        }

        .stApp [data-testid="stMain"]
        button[data-baseweb="tab"][aria-selected="true"] {

            color: #2563EB !important;
            border-bottom-color: #2563EB !important;
        }


        /* =====================================
           INPUT LABELS
        ===================================== */

        .stApp [data-testid="stMain"]
        [data-testid="stWidgetLabel"] p {

            color: #334155 !important;
            font-weight: 650 !important;
        }


        /* =====================================
           BUTTONS
        ===================================== */

        .stApp [data-testid="stMain"]
        div.stButton > button,
        .stApp [data-testid="stMain"]
        div.stDownloadButton > button {

            background: linear-gradient(
                100deg,
                #0F766E,
                #2563EB
            ) !important;

            color: #FFFFFF !important;
            border: none !important;
            border-radius: 9px !important;
            font-weight: 700 !important;
            min-height: 40px;
            transition: 0.2s ease;
        }

        .stApp [data-testid="stMain"]
        div.stButton > button:hover,
        .stApp [data-testid="stMain"]
        div.stDownloadButton > button:hover {

            background: linear-gradient(
                100deg,
                #115E59,
                #1D4ED8
            ) !important;

            color: #FFFFFF !important;
            transform: translateY(-1px);
        }


        /* =====================================
           DATA TABLES
        ===================================== */

        .stApp [data-testid="stMain"]
        [data-testid="stDataFrame"] {

            background: #FFFFFF !important;
            border: 1px solid #DCE7F5;
            border-radius: 12px;
            overflow: hidden;
        }


        /* =====================================
           SIDEBAR
        ===================================== */

        [data-testid="stSidebar"] {

            background: #14243A !important;
        }

        [data-testid="stSidebar"] * {

            color: #FFFFFF !important;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label {

            font-weight: 600;
        }


        /* =====================================
           DIVIDERS AND CAPTIONS
        ===================================== */

        .stApp [data-testid="stMain"] hr {

            border-color: #D6E3F1 !important;
        }

        .stApp [data-testid="stMain"]
        [data-testid="stCaptionContainer"] p {

            color: #64748B !important;
        }


        /* =====================================
           RESPONSIVE HEADING SIZE
        ===================================== */

        @media (max-width: 768px) {

            .stApp [data-testid="stMain"] .main-title,
            .stApp [data-testid="stMain"] .booking-header,
            .stApp [data-testid="stMain"] .finance-title,
            .stApp [data-testid="stMain"] .guest-heading,
            .stApp [data-testid="stMain"] .room-title,
            .stApp [data-testid="stMain"] .ai-title {

                font-size: 26px !important;
            }

        }

        #MainMenu,
        footer {
            visibility: hidden;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
