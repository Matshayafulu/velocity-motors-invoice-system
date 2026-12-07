
import streamlit as st

from modules.utilities.style import apply_custom_style
from modules.database.manager import (
    initialise_database,
    get_all_invoices
)

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="MATRIX MOTORS | Invoice Management",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_style()

# -----------------------------------------
# DATABASE
# -----------------------------------------

initialise_database()

try:
    invoices = get_all_invoices()
    database_available = True

except Exception as error:
    invoices = []
    database_available = False
    database_error = str(error)

# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("MATRIX MOTORS")

st.subheader("AI Invoice Processing System")

st.caption(
    "Invoice Management | Data Extraction | Verification | Approval"
)

st.divider()

# -----------------------------------------
# SYSTEM OVERVIEW
# -----------------------------------------

st.subheader("System Overview")

if database_available:

    total_invoices = len(invoices)

    completed_invoices = sum(
        invoice.get("status") == "COMPLETED"
        for invoice in invoices
    )

    pending_approval = sum(
        invoice.get("status") == "APPROVAL"
        for invoice in invoices
    )

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Total Invoices",
            value=total_invoices
        )

    with col2:
        st.metric(
            label="Completed Invoices",
            value=completed_invoices
        )

    with col3:
        st.metric(
            label="Awaiting Approval",
            value=pending_approval
        )

else:
    st.error(
        "The invoice database could not be accessed. "
        "System information is currently unavailable."
    )

    st.caption(database_error)

st.divider()

# -----------------------------------------
# SYSTEM FUNCTIONS
# -----------------------------------------

st.subheader("System Functions")

st.write(
    "Access the main functions of the invoice processing platform."
)

col1, col2 = st.columns(2)

with col1:
    with st.container(border=True):
        st.markdown("**Invoice Processing**")

        st.write(
            "Upload PDF and image invoices, extract document "
            "content and structure invoice information using AI."
        )

        st.page_link(
            "pages/upload.py",
            label="Open Invoice Upload",
            icon=":material/upload_file:"
        )

    with st.container(border=True):
        st.markdown("**Invoice Review**")

        st.write(
            "Examine extracted invoice information, review "
            "validation findings and record approval decisions."
        )

        st.page_link(
            "pages/review.py",
            label="Open Invoice Review",
            icon=":material/fact_check:"
        )

    with st.container(border=True):
        st.markdown("**Invoice History**")

        st.write(
            "Search and access previously received invoices "
            "and their processing records."
        )

        st.page_link(
            "pages/history.py",
            label="Open Invoice History",
            icon=":material/history:"
        )

with col2:
    with st.container(border=True):
        st.markdown("**Command Centre**")

        st.write(
            "Monitor invoice volumes, processing stages, "
            "workflow queues and outstanding exceptions."
        )

        st.page_link(
            "pages/dashboard.py",
            label="Open Command Centre",
            icon=":material/dashboard:"
        )

    with st.container(border=True):
        st.markdown("**Reports and Exports**")

        st.write(
            "Access invoice summaries, financial information "
            "and downloadable processing reports."
        )

        st.page_link(
            "pages/reports.py",
            label="Open Reports",
            icon=":material/assessment:"
        )

st.divider()

# -----------------------------------------
# SYSTEM STATUS
# -----------------------------------------

st.subheader("System Information")

if database_available:
    st.caption("Database connection: Available")
else:
    st.caption("Database connection: Unavailable")

st.caption(
    "MATRIX MOTORS | AI Invoice Processing System"
)
