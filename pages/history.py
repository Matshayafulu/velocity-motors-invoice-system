
import streamlit as st
import pandas as pd
from modules.utilities.style import apply_custom_style

st.set_page_config(
    page_title="Invoice History",
    page_icon="📚",
    layout="wide"
)

apply_custom_style()

st.title("📚 Invoice History")

st.write(
    "View previously processed invoices and their current status."
)

st.divider()

# Sample invoice records
invoice_data = [
    {
        "Invoice Number": "INV-001",
        "Supplier": "ABC Office Supplies",
        "Date": "2026-12-01",
        "Total": 1150.00,
        "Status": "Approved"
    },
    {
        "Invoice Number": "INV-002",
        "Supplier": "Cape Tech Solutions",
        "Date": "2026-12-02",
        "Total": 2500.00,
        "Status": "Pending Review"
    },
    {
        "Invoice Number": "INV-003",
        "Supplier": "City Cleaning Services",
        "Date": "2026-12-03",
        "Total": 850.00,
        "Status": "Rejected"
    }
]

# Convert records into a DataFrame
df = pd.DataFrame(invoice_data)

# Summary metrics
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Records", len(df))

with col2:
    st.metric(
        "Approved",
        len(df[df["Status"] == "Approved"])
    )

with col3:
    st.metric(
        "Pending Review",
        len(df[df["Status"] == "Pending Review"])
    )

st.divider()

# Search invoices
st.subheader("Search Invoice Records")

search_term = st.text_input(
    "Search by invoice number or supplier",
    placeholder="Enter invoice number or supplier name..."
)

if search_term:
    filtered_df = df[
        df["Invoice Number"].str.contains(
            search_term, case=False
        ) |
        df["Supplier"].str.contains(
            search_term, case=False
        )
    ]
else:
    filtered_df = df

# Display invoice history
st.subheader("Invoice Records")

st.dataframe(
    filtered_df,
    width="stretch",
    hide_index=True
)

st.caption(
    "Currently displaying sample records. "
    "Database integration will be added later."
)
