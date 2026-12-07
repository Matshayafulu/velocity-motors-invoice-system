
import streamlit as st
import pandas as pd
from pathlib import Path

from modules.utilities.style import apply_custom_style
from modules.database.manager import (
    initialise_database,
    get_all_invoices,
    get_audit_trail
)

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="MATRIX MOTORS | Invoice History",
    page_icon=None,
    layout="wide"
)

apply_custom_style()

# -----------------------------------------
# DATABASE
# -----------------------------------------

initialise_database()

try:
    invoices = get_all_invoices()

except Exception as error:
    st.error("Invoice history could not be retrieved.")
    st.exception(error)
    st.stop()

# -----------------------------------------
# PAGE HEADER
# -----------------------------------------

st.title("Invoice Register and History")

st.caption(
    "Access stored invoice records, financial information "
    "and historical workflow activity."
)

st.divider()

# -----------------------------------------
# SUMMARY METRICS
# -----------------------------------------

total_records = len(invoices)

completed_records = sum(
    invoice.get("status") == "COMPLETED"
    for invoice in invoices
)

pending_records = sum(
    invoice.get("status") in [
        "RECEIVED",
        "CAPTURE",
        "VERIFICATION",
        "DUPLICATE_CHECK",
        "APPROVAL"
    ]
    for invoice in invoices
)

exception_records = sum(
    invoice.get("status") in [
        "NEEDS_CORRECTION",
        "DUPLICATE_FLAGGED",
        "REJECTED"
    ]
    for invoice in invoices
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Records", total_records)

with col2:
    st.metric("Completed", completed_records)

with col3:
    st.metric("In Progress", pending_records)

with col4:
    st.metric("Exceptions", exception_records)

st.divider()

# -----------------------------------------
# SEARCH AND FILTERS
# -----------------------------------------

st.subheader("Search and Filter Records")

col1, col2 = st.columns([2, 1])

with col1:
    search_term = st.text_input(
        "Search invoices",
        placeholder="Enter invoice number, supplier or filename"
    )

with col2:
    available_statuses = sorted({
        invoice.get("status", "UNKNOWN")
        for invoice in invoices
    })

    status_filter = st.selectbox(
        "Workflow Status",
        options=["All Statuses"] + available_statuses
    )

# -----------------------------------------
# FILTER INVOICES
# -----------------------------------------

filtered_invoices = []

for invoice in invoices:

    supplier = str(invoice.get("supplier_name") or "")
    invoice_number = str(invoice.get("invoice_number") or "")
    filename = str(invoice.get("original_filename") or "")

    search_match = (
        not search_term
        or search_term.lower() in supplier.lower()
        or search_term.lower() in invoice_number.lower()
        or search_term.lower() in filename.lower()
    )

    status_match = (
        status_filter == "All Statuses"
        or invoice.get("status") == status_filter
    )

    if search_match and status_match:
        filtered_invoices.append(invoice)

# -----------------------------------------
# INVOICE REGISTER
# -----------------------------------------

st.divider()

st.subheader("Invoice Records")

if filtered_invoices:

    register_data = []

    for invoice in filtered_invoices:

        register_data.append({
            "Invoice Number": invoice.get("invoice_number") or "Not captured",
            "Supplier": invoice.get("supplier_name") or "Not captured",
            "Invoice Date": invoice.get("invoice_date") or "Not captured",
            "Direction": invoice.get("transaction_direction") or "Not classified",
            "Transaction Category": invoice.get("transaction_category") or "Not classified",
            "Total Amount (ZAR)": invoice.get("total_amount"),
            "Workflow Status": invoice.get("status", ""),
            "Queue": invoice.get("queue", "")
        })

    register_df = pd.DataFrame(register_data)

    st.dataframe(
        register_df,
        width="stretch",
        hide_index=True
    )

    # -----------------------------------------
    # CSV EXPORT
    # -----------------------------------------

    csv_data = register_df.to_csv(index=False).encode("utf-8-sig")

    st.download_button(
        label="Export Invoice Register to CSV",
        data=csv_data,
        file_name="matrix_motors_invoice_register.csv",
        mime="text/csv"
    )

else:

    if invoices:
        st.info(
            "No invoice records match the selected search "
            "criteria or workflow status."
        )
    else:
        st.info(
            "No invoice records are currently available in the database."
        )

# -----------------------------------------
# INDIVIDUAL INVOICE RECORD
# -----------------------------------------

st.divider()

st.subheader("Invoice Record Details")

if filtered_invoices:

    invoice_options = {
        (
            f"{invoice.get('invoice_number') or invoice.get('original_filename')} "
            f"| {invoice.get('supplier_name') or 'Supplier not captured'} "
            f"| {invoice.get('status')}"
        ): invoice
        for invoice in filtered_invoices
    }

    selected_invoice_label = st.selectbox(
        "Select an invoice record",
        options=list(invoice_options.keys())
    )

    selected_invoice = invoice_options[selected_invoice_label]

    structured_data = selected_invoice.get("structured_data") or {}

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Document Information**")

        st.write(
            "Original filename:",
            selected_invoice.get("original_filename", "Not available")
        )

        st.write(
            "Stored filename:",
            selected_invoice.get("stored_filename", "Not available")
        )

        st.write(
            "Invoice reference:",
            selected_invoice.get("invoice_id", "Not available")
        )

        st.write(
            "Uploaded:",
            selected_invoice.get("uploaded_at", "Not available")
        )

        st.write(
            "Current status:",
            selected_invoice.get("status", "Not available")
        )

        st.write(
            "Current queue:",
            selected_invoice.get("queue", "Not available")
        )

    with col2:

        st.markdown("**Supplier and Transaction Information**")

        st.write(
            "Supplier:",
            selected_invoice.get("supplier_name") or "Not captured"
        )

        st.write(
            "Supplier VAT number:",
            selected_invoice.get("supplier_vat_number") or "Not captured"
        )

        st.write(
            "Invoice number:",
            selected_invoice.get("invoice_number") or "Not captured"
        )

        st.write(
            "Invoice date:",
            selected_invoice.get("invoice_date") or "Not captured"
        )

        st.write(
            "Transaction direction:",
            selected_invoice.get("transaction_direction") or "Not classified"
        )

        st.write(
            "Transaction category:",
            selected_invoice.get("transaction_category") or "Not classified"
        )

    st.divider()

    st.markdown("**Financial Information**")

    financial_col1, financial_col2, financial_col3 = st.columns(3)

    with financial_col1:
        st.metric(
            "Subtotal",
            f"R {selected_invoice.get('subtotal') or 0:,.2f}"
        )

    with financial_col2:
        st.metric(
            "VAT Amount",
            f"R {selected_invoice.get('vat_amount') or 0:,.2f}"
        )

    with financial_col3:
        st.metric(
            "Total Amount",
            f"R {selected_invoice.get('total_amount') or 0:,.2f}"
        )

    st.write(
        "**Description:**",
        selected_invoice.get("description") or "Not captured"
    )

    # -----------------------------------------
    # ORIGINAL DOCUMENT DOWNLOAD
    # -----------------------------------------

    st.divider()

    st.markdown("**Original Invoice Document**")

    project_root = Path(__file__).resolve().parents[1]
    upload_folder = (project_root / "data" / "invoices").resolve()

    stored_path = Path(
        selected_invoice.get("file_path", "")
    )

    try:

        resolved_path = stored_path.resolve(strict=True)

        if (
            resolved_path.is_relative_to(upload_folder)
            and resolved_path.is_file()
        ):

            with open(resolved_path, "rb") as document:

                document_bytes = document.read()

            st.download_button(
                label="Download Original Invoice",
                data=document_bytes,
                file_name=selected_invoice.get(
                    "original_filename",
                    "invoice_document"
                ),
                mime="application/octet-stream"
            )

        else:

            st.warning(
                "The original document is unavailable at its recorded location."
            )

    except (OSError, ValueError):

        st.warning(
            "The original document could not be accessed."
        )

    # -----------------------------------------
    # AI STRUCTURED DATA
    # -----------------------------------------

    with st.expander("View Complete Structured Invoice Data"):

        st.json(structured_data)

    # -----------------------------------------
    # AUDIT TRAIL
    # -----------------------------------------

    st.divider()

    st.subheader("Workflow Audit Trail")

    invoice_id = selected_invoice.get("invoice_id")

    try:

        audit_events = get_audit_trail(invoice_id)

        if audit_events:

            audit_df = pd.DataFrame([
                {
                    "Event": event.get("event_type", ""),
                    "Actor": event.get("actor", ""),
                    "Details": event.get("details", ""),
                    "Timestamp": event.get("timestamp", "")
                }
                for event in audit_events
            ])

            st.dataframe(
                audit_df,
                width="stretch",
                hide_index=True
            )

        else:

            st.info(
                "No audit events are currently recorded for this invoice."
            )

    except Exception as error:

        st.error("The workflow audit trail could not be retrieved.")
        st.exception(error)

# -----------------------------------------
# PAGE FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "MATRIX MOTORS | Invoice Register and Processing History"
)
