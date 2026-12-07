
import streamlit as st


def apply_custom_style():
    st.markdown("""
        <style>

        /* =====================================
           MATRIX MOTORS - GLOBAL THEME
        ===================================== */

        :root {
            --navy: #14243A;
            --navy-light: #203852;
            --blue: #315B82;
            --gold: #B89A5A;
            --background: #F3F5F8;
            --white: #FFFFFF;
            --text: #263445;
            --muted: #718096;
            --border: #DCE3EB;

            /* Shared functional button colours */
            --button-bg: #14243A;
            --button-hover: #315B82;
            --button-active: #0B1727;
            --button-text: #FFFFFF;
            --button-border: #B89A5A;
            --focus-ring: #1D4ED8;
        }

        /* Application background */

        .stApp {
            background-color: var(--background);
            color: var(--text);
            font-family: Arial, sans-serif;
        }

        .main .block-container {
            padding: 2rem 2rem 3rem;
            max-width: 1450px;
            width: 100%;
            box-sizing: border-box;
        }

        /* Prevent content from overflowing */

        .stApp,
        .main,
        .main .block-container {
            min-width: 0;
        }

        /* =====================================
           HEADINGS AND TEXT
        ===================================== */

        h1, h2, h3 {
            color: var(--navy) !important;
            font-weight: 700 !important;
            letter-spacing: -0.4px;
        }

        h1 {
            font-size: 2rem !important;
        }

        h2 {
            font-size: 1.5rem !important;
        }

        h3 {
            font-size: 1.15rem !important;
        }

        p, label, .stMarkdown {
            color: var(--text);
        }

        /* =====================================
           SIDEBAR
        ===================================== */

        [data-testid="stSidebar"] {
            background-color: var(--navy);
            border-right: 1px solid var(--navy-light);
        }

        [data-testid="stSidebar"] * {
            color: var(--white);
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3 {
            color: var(--white) !important;
        }

        [data-testid="stSidebar"] a {
            color: #E1EAF3 !important;
            font-weight: 500;
        }

        [data-testid="stSidebar"] a:hover {
            color: var(--gold) !important;
        }

        /* =====================================
           METRIC CARDS
        ===================================== */

        [data-testid="stMetric"] {
            background-color: var(--white);
            padding: 20px;
            border-radius: 10px;
            border: 1px solid var(--border);
            border-top: 3px solid var(--gold);
            box-shadow: 0 2px 7px rgba(20, 36, 58, 0.04);
            min-width: 0;
        }

        [data-testid="stMetricLabel"] {
            color: var(--muted) !important;
            font-weight: 600;
        }

        [data-testid="stMetricValue"] {
            color: var(--navy) !important;
            font-weight: 700;
            overflow-wrap: anywhere;
        }

        /* =====================================
           ALL FUNCTIONAL BUTTONS
           ONE CONSISTENT DESIGN
        ===================================== */

        .stButton > button,
        .stDownloadButton > button,
        .stFormSubmitButton > button,
        .stLinkButton > a,
        [data-testid="stButton"] button,
        [data-testid="stDownloadButton"] button,
        [data-testid="stFormSubmitButton"] button,
        [data-testid="stLinkButton"] a {

            background-color: var(--button-bg) !important;
            color: var(--button-text) !important;

            border: 1px solid var(--button-border) !important;
            border-radius: 7px !important;

            padding: 10px 20px !important;
            min-height: 44px;

            font-family: Arial, sans-serif !important;
            font-size: 0.95rem !important;
            font-weight: 600 !important;

            width: auto;
            max-width: 100%;

            white-space: normal !important;
            overflow-wrap: anywhere;

            box-shadow: none !important;

            transition:
                background-color 0.2s ease,
                border-color 0.2s ease,
                box-shadow 0.2s ease,
                transform 0.2s ease;
        }

        /* Keep nested button labels and icons visible */

        .stButton > button *,
        .stDownloadButton > button *,
        .stFormSubmitButton > button *,
        [data-testid="stButton"] button *,
        [data-testid="stDownloadButton"] button *,
        [data-testid="stFormSubmitButton"] button * {
            color: var(--button-text) !important;
        }

        /* Hover state */

        .stButton > button:hover,
        .stDownloadButton > button:hover,
        .stFormSubmitButton > button:hover,
        .stLinkButton > a:hover,
        [data-testid="stButton"] button:hover,
        [data-testid="stDownloadButton"] button:hover,
        [data-testid="stFormSubmitButton"] button:hover,
        [data-testid="stLinkButton"] a:hover {

            background-color: var(--button-hover) !important;
            color: var(--white) !important;
            border-color: var(--gold) !important;

            box-shadow: 0 3px 8px rgba(20, 36, 58, 0.18) !important;
        }

        /* Keyboard accessibility */

        .stButton > button:focus-visible,
        .stDownloadButton > button:focus-visible,
        .stFormSubmitButton > button:focus-visible,
        .stLinkButton > a:focus-visible,
        [data-testid="stButton"] button:focus-visible,
        [data-testid="stDownloadButton"] button:focus-visible,
        [data-testid="stFormSubmitButton"] button:focus-visible,
        [data-testid="stLinkButton"] a:focus-visible {

            outline: 3px solid var(--focus-ring) !important;
            outline-offset: 3px !important;
            box-shadow: 0 0 0 2px var(--white) !important;
        }

        /* Pressed / active state */

        .stButton > button:active,
        .stDownloadButton > button:active,
        .stFormSubmitButton > button:active,
        .stLinkButton > a:active,
        [data-testid="stButton"] button:active,
        [data-testid="stDownloadButton"] button:active,
        [data-testid="stFormSubmitButton"] button:active,
        [data-testid="stLinkButton"] a:active {

            background-color: var(--button-active) !important;
            color: var(--white) !important;
            border-color: var(--gold) !important;
            transform: translateY(1px);
        }

        /* Disabled buttons remain readable */

        .stButton > button:disabled,
        .stDownloadButton > button:disabled,
        .stFormSubmitButton > button:disabled,
        [data-testid="stButton"] button:disabled,
        [data-testid="stDownloadButton"] button:disabled,
        [data-testid="stFormSubmitButton"] button:disabled {

            background-color: #526579 !important;
            color: #FFFFFF !important;
            border-color: #526579 !important;
            opacity: 1 !important;
            cursor: not-allowed;
            box-shadow: none !important;
        }

        /* =====================================
           INPUT FIELDS
        ===================================== */

        .stTextInput input,
        .stNumberInput input,
        .stDateInput input,
        .stTextArea textarea {
            background-color: var(--white);
            color: var(--text);
            border-radius: 6px;
            border: 1px solid var(--border);
            max-width: 100%;
        }

        .stSelectbox div[data-baseweb="select"],
        .stMultiSelect div[data-baseweb="select"] {
            background-color: var(--white);
            border-radius: 6px;
            max-width: 100%;
        }

        .stTextInput input:focus,
        .stNumberInput input:focus,
        .stDateInput input:focus,
        .stTextArea textarea:focus {
            border-color: var(--blue);
            box-shadow: 0 0 0 1px var(--blue);
        }

        /* =====================================
           FILE UPLOADER
        ===================================== */

        [data-testid="stFileUploader"] {
            background-color: var(--white);
            border: 1px dashed #AAB8C7;
            border-radius: 8px;
            padding: 15px;
            max-width: 100%;
            box-sizing: border-box;
        }

        /* =====================================
           DATA TABLES
        ===================================== */

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            background-color: var(--white);
            border: 1px solid var(--border);
            border-radius: 8px;
            overflow: auto;
            max-width: 100%;
        }

        /* =====================================
           ALERTS AND STATUS MESSAGES
        ===================================== */

        [data-testid="stAlert"] {
            border-radius: 7px;
            border-left-width: 4px;
            max-width: 100%;
            box-sizing: border-box;
        }

        /* =====================================
           EXPANDERS
        ===================================== */

        [data-testid="stExpander"] {
            background-color: var(--white);
            border: 1px solid var(--border);
            border-radius: 8px;
            max-width: 100%;
        }

        /* =====================================
           TABS
        ===================================== */

        .stTabs [data-baseweb="tab-list"] {
            gap: 12px;
            border-bottom: 1px solid var(--border);
            overflow-x: auto;
        }

        .stTabs [data-baseweb="tab"] {
            color: var(--muted);
            font-weight: 600;
            white-space: nowrap;
        }

        .stTabs [aria-selected="true"] {
            color: var(--navy) !important;
            border-bottom-color: var(--gold) !important;
        }

        /* =====================================
           DIVIDERS AND SCROLLBAR
        ===================================== */

        hr {
            border-color: var(--border);
        }

        ::-webkit-scrollbar {
            width: 8px;
            height: 8px;
        }

        ::-webkit-scrollbar-thumb {
            background-color: #AAB8C7;
            border-radius: 8px;
        }

        ::-webkit-scrollbar-track {
            background-color: var(--background);
        }

        /* =====================================
           RESPONSIVE DESIGN - TABLETS
        ===================================== */

        @media screen and (max-width: 992px) {

            .main .block-container {
                padding: 1.5rem 1.25rem 2rem;
            }

            h1 {
                font-size: 1.75rem !important;
            }

            h2 {
                font-size: 1.35rem !important;
            }

            [data-testid="stMetric"] {
                padding: 15px;
            }

        }

        /* =====================================
           RESPONSIVE DESIGN - MOBILE
        ===================================== */

        @media screen and (max-width: 640px) {

            .main .block-container {
                padding: 1rem 0.75rem 2rem;
            }

            h1 {
                font-size: 1.5rem !important;
            }

            h2 {
                font-size: 1.25rem !important;
            }

            h3 {
                font-size: 1.05rem !important;
            }

            /* Stack columns on narrow screens */

            [data-testid="stHorizontalBlock"] {
                flex-wrap: wrap !important;
                gap: 0.75rem !important;
            }

            [data-testid="column"] {
                min-width: 100% !important;
                width: 100% !important;
                flex: 1 1 100% !important;
            }

            /* Functional buttons become touch-friendly */

            .stButton > button,
            .stDownloadButton > button,
            .stFormSubmitButton > button,
            .stLinkButton > a,
            [data-testid="stButton"] button,
            [data-testid="stDownloadButton"] button,
            [data-testid="stFormSubmitButton"] button,
            [data-testid="stLinkButton"] a {

                width: 100% !important;
                min-height: 46px;
                padding: 12px 16px !important;
                font-size: 0.95rem !important;
                box-sizing: border-box;
            }

            [data-testid="stMetric"] {
                padding: 14px;
            }

            [data-testid="stFileUploader"] {
                padding: 10px;
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 6px;
            }

            [data-testid="stSidebar"] {
                max-width: 85vw;
            }

        }

        /* =====================================
           REDUCED MOTION ACCESSIBILITY
        ===================================== */

        @media (prefers-reduced-motion: reduce) {

            .stButton > button,
            .stDownloadButton > button,
            .stFormSubmitButton > button,
            .stLinkButton > a,
            [data-testid="stButton"] button,
            [data-testid="stDownloadButton"] button,
            [data-testid="stFormSubmitButton"] button,
            [data-testid="stLinkButton"] a {

                transition: none !important;
                transform: none !important;
            }

        }

        </style>
    """, unsafe_allow_html=True)
