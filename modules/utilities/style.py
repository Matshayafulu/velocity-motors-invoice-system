
import streamlit as st


def apply_custom_style():
    st.markdown("""
        <style>
        /* Main application background */
        .stApp {
            background-color: #F4F7FB;
            color: #1E293B;
        }

        /* Main headings */
        h1, h2, h3 {
            color: #172B4D;
            font-weight: 700;
        }

        /* Sidebar */
        [data-testid="stSidebar"] {
            background-color: #14243A;
        }

        [data-testid="stSidebar"] * {
            color: white;
        }

        /* Metric cards */
        [data-testid="stMetric"] {
            background-color: white;
            padding: 20px;
            border-radius: 12px;
            border: 1px solid #E2E8F0;
        }

        /* Buttons */
        .stButton > button {
            background-color: #2563EB;
            color: white;
            border-radius: 8px;
            border: none;
            padding: 10px 20px;
            font-weight: 600;
        }

        .stButton > button:hover {
            background-color: #1D4ED8;
            color: white;
            border: none;
        }

        /* Input fields */
        .stTextInput input,
        .stNumberInput input,
        .stSelectbox div[data-baseweb="select"] {
            border-radius: 8px;
        }

        /* Data tables */
        [data-testid="stDataFrame"] {
            border-radius: 10px;
            overflow: hidden;
        }

        /* Dividers */
        hr {
            border-color: #E2E8F0;
        }
        </style>
    """, unsafe_allow_html=True)
