
import streamlit as st
from modules.utilities.style import apply_custom_style

st.set_page_config(
    page_title="AI Invoice Processing System",
    page_icon="📄",
    layout="wide"
)
apply_custom_style()

st.title("📄 AI Invoice Processing System")

st.write(
    "Welcome to the AI-powered invoice processing platform."
)

st.divider()

st.subheader("Dashboard Overview")

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Invoices", 0)

with col2:
    st.metric("Processed Invoices", 0)

with col3:
    st.metric("Pending Review", 0)

st.divider()

st.subheader("Getting Started")

st.write(
    "Upload your invoices, extract their information, "
    "validate the results and review them before saving."
)

st.info(
    "Your invoice processing system is being configured. "
    "Use the navigation menu to access its different sections."
)
