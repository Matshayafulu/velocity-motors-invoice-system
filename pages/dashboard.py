
import streamlit as st
import pandas as pd

from modules.utilities.style import apply_custom_style
from modules.database.manager import (
    initialise_database,
    get_all_invoices,
    get_audit_trail
)
from modules.utilities.workflow import (
    get_invoice_queue
)

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="MATRIX MOTORS | Command Centre",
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
    database_available = True

except Exception as error:
    invoices = []
    database_available = False
    database_error = str(error)

# -----------------------------------------
# HEADER
# -----------------------------------------

st.title("MATRIX MOTORS")
st.subheader("Invoice Processing Command Centre")

st.caption(
    "Dealership Asset Transactions | "
    "Purchase of Goods and Services"
)

st.divider()

# -----------------------------------------
# DATABASE STATUS
# -----------------------------------------

if not database_available:
    st.error(
        "Unable to retrieve invoice records from the database."
    )
    st.exception(database_error)
    st.stop()

# -----------------------------------------
# KEY PERFORMANCE INDICATORS
# -----------------------------------------

total_invoices = len(invoices)

completed = sum(
    invoice.get("status") == "COMPLETED"
    for invoice in invoices
)

pending_approval = sum(
    invoice.get("status") == "APPROVAL"
    for invoice in invoices
)

exceptions = sum(
    invoice.get("status") in [
        "NEEDS_CORRECTION",
        "DUPLICATE_FLAGGED",
        "REJECTED"
    ]
    for invoice in invoices
)

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Total Invoices", total_invoices)

with col2:
    st.metric("Completed Invoices", completed)

with col3:
    st.metric("Awaiting Approval", pending_approval)

with col4:
    st.metric("Exceptions", exceptions)

st.divider()

# -----------------------------------------
# PROCESSING QUEUES
# -----------------------------------------

st.subheader("Processing Queues")

queue_labels = {
    "INCOMING_QUEUE": "Incoming",
    "CAPTURE_QUEUE": "Capture",
    "VERIFICATION_QUEUE": "Verification",
    "DUPLICATE_CHECK_QUEUE": "Duplicate Checking",
    "DUPLICATE_REVIEW_QUEUE": "Duplicate Review",
    "APPROVAL_QUEUE": "Approval",
    "CORRECTION_QUEUE": "Needs Correction",
    "COMPLETED_QUEUE": "Completed",
    "REJECTED_QUEUE": "Rejected"
}

queue_counts = {
    queue: 0 for queue in queue_labels
}

for invoice in invoices:
    queue = get_invoice_queue(invoice)

    if queue in queue_counts:
        queue_counts[queue] += 1

queue_columns = st.columns(3)

for index, (queue, label) in enumerate(queue_labels.items()):
    with queue_columns[index % 3]:
        st.metric(
            label,
            queue_counts[queue]
        )

st.divider()

# -----------------------------------------
# WORKFLOW OVERVIEW
# -----------------------------------------

st.subheader("Workflow Overview")

workflow_stages = [
    ("RECEIVED", "Invoice Received"),
    ("CAPTURE", "Invoice Capture"),
    ("VERIFICATION", "Invoice Verification"),
    ("DUPLICATE_CHECK", "Duplicate Checking"),
    ("APPROVAL", "Approval"),
    ("COMPLETED", "Record Keeping and Reporting")
]

workflow_columns = st.columns(3)

for index, (state, label) in enumerate(workflow_stages):

    count = sum(
        invoice.get("status") == state
        for invoice in invoices
    )

    with workflow_columns[index % 3]:
        st.markdown(f"**{label}**")
        st.metric("Invoices at this stage", count)

st.divider()

# -----------------------------------------
# INVOICE REGISTER
# -----------------------------------------

st.subheader("Invoice Register")

if invoices:

    invoice_table = []

    for invoice in invoices:
        invoice_table.append({
            "Invoice Number": invoice.get("invoice_number") or "Not captured",
            "Supplier": invoice.get("supplier_name") or "Not captured",
            "Direction": invoice.get("transaction_direction") or "Not classified",
            "Transaction Category": invoice.get("transaction_category") or "Not classified",
            "Total Amount (ZAR)": invoice.get("total_amount"),
            "Status": invoice.get("status", ""),
            "Queue": get_invoice_queue(invoice)
        })

    invoice_df = pd.DataFrame(invoice_table)

    st.dataframe(
        invoice_df,
        width="stretch",
        hide_index=True
    )

else:
    st.info(
        "No invoice records are currently available. "
        "Received invoices will appear here."
    )

st.divider()

# -----------------------------------------
# RECENT WORKFLOW ACTIVITY
# -----------------------------------------

st.subheader("Recent Workflow Activity")

activity = []

for invoice in invoices:

    invoice_id = invoice.get("invoice_id")

    if not invoice_id:
        continue

    try:
        events = get_audit_trail(invoice_id)

        for event in events:
            activity.append({
                "Invoice Number": invoice.get("invoice_number") or invoice.get("original_filename", "Unknown"),
                "Event": event.get("event_type", ""),
                "Actor": event.get("actor", ""),
                "Details": event.get("details", ""),
                "Timestamp": event.get("timestamp", "")
            })

    except Exception:
        continue

activity.sort(
    key=lambda item: item["Timestamp"],
    reverse=True
)

if activity:

    activity_df = pd.DataFrame(activity[:10])

    st.dataframe(
        activity_df,
        width="stretch",
        hide_index=True
    )

else:
    st.info(
        "No workflow activity has been recorded."
    )

st.divider()

# -----------------------------------------
# SYSTEM FOOTER
# -----------------------------------------

st.caption(
    "MATRIX MOTORS | Invoice Processing System | Command Centre"
)
