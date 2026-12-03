
import streamlit as st
from modules.utilities.style import apply_custom_style

st.set_page_config(
    page_title="Review Invoice",
    page_icon="🔍",
    layout="wide"
)
apply_custom_style()

st.title("🔍 Invoice Review")
st.write(
    "Review and correct the information extracted from an invoice "
    "before it is approved."
)

st.divider()

# Sample extracted invoice information
st.subheader("Extracted Invoice Information")

with st.form("invoice_review_form"):

    col1, col2 = st.columns(2)

    with col1:
        invoice_number = st.text_input(
            "Invoice Number",
            value="INV-2026-001"
        )

        supplier_name = st.text_input(
            "Supplier Name",
            value="ABC Office Supplies"
        )

        supplier_email = st.text_input(
            "Supplier Email",
            value="accounts@abc-supplies.co.za"
        )

    with col2:
        invoice_date = st.text_input(
            "Invoice Date",
            value="2026-12-01"
        )

        due_date = st.text_input(
            "Due Date",
            value="2026-12-31"
        )

        currency = st.selectbox(
            "Currency",
            ["ZAR", "USD", "EUR", "GBP"]
        )

    st.divider()

    st.subheader("Financial Information")

    col3, col4, col5 = st.columns(3)

    with col3:
        subtotal = st.number_input(
            "Subtotal",
            min_value=0.0,
            value=1000.0,
            step=100.0
        )

    with col4:
        vat_amount = st.number_input(
            "VAT Amount",
            min_value=0.0,
            value=150.0,
            step=10.0
        )

    with col5:
        total_amount = st.number_input(
            "Total Amount",
            min_value=0.0,
            value=1150.0,
            step=100.0
        )

    st.divider()

    st.subheader("Review Decision")

    review_notes = st.text_area(
        "Review Notes",
        placeholder="Enter any corrections or observations..."
    )

    decision = st.radio(
        "Select review decision",
        ["Approve", "Needs Correction", "Reject"],
        horizontal=True
    )

    submitted = st.form_submit_button(
        "Submit Review",
        type="primary"
    )

    if submitted:

        st.session_state["reviewed_invoice"] = {
            "invoice_number": invoice_number,
            "supplier_name": supplier_name,
            "supplier_email": supplier_email,
            "invoice_date": invoice_date,
            "due_date": due_date,
            "currency": currency,
            "subtotal": subtotal,
            "vat_amount": vat_amount,
            "total_amount": total_amount,
            "review_notes": review_notes,
            "decision": decision
        }

        if decision == "Approve":
            st.success("Invoice approved successfully!")

        elif decision == "Needs Correction":
            st.warning("Invoice marked for correction.")

        else:
            st.error("Invoice rejected.")

if "reviewed_invoice" in st.session_state:

    st.divider()
    st.subheader("Submitted Review")

    st.json(st.session_state["reviewed_invoice"])
