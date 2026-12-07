
import streamlit as st
import pandas as pd
from io import BytesIO
from datetime import date

from modules.utilities.style import apply_custom_style
from modules.database.manager import (
    initialise_database,
    get_all_invoices
)

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="MATRIX MOTORS | Reports",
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
    st.error("Reporting data could not be retrieved.")
    st.exception(error)
    st.stop()

# -----------------------------------------
# PAGE HEADER
# -----------------------------------------

st.title("Management Reports")

st.caption(
    "Financial summaries, invoice processing performance "
    "and transaction analysis."
)

st.divider()

# -----------------------------------------
# CHECK AVAILABLE RECORDS
# -----------------------------------------

if not invoices:

    st.info(
        "No invoice records are currently available. "
        "Reports will be generated when invoices have been received."
    )

    st.stop()

# -----------------------------------------
# PREPARE REPORT DATA
# -----------------------------------------

df = pd.DataFrame(invoices)

# Convert monetary fields to numeric values
financial_columns = [
    "subtotal",
    "vat_amount",
    "total_amount",
    "quantity"
]

for column in financial_columns:
    if column not in df.columns:
        df[column] = 0

    df[column] = pd.to_numeric(
        df[column],
        errors="coerce"
    ).fillna(0)

# Prepare invoice dates
if "invoice_date" not in df.columns:
    df["invoice_date"] = None

df["invoice_date_parsed"] = pd.to_datetime(
    df["invoice_date"],
    errors="coerce"
)

# Prepare missing classification fields
for column in [
    "supplier_name",
    "transaction_direction",
    "transaction_category",
    "status",
    "invoice_number"
]:
    if column not in df.columns:
        df[column] = None

df["supplier_name"] = (
    df["supplier_name"].fillna("Not captured")
)

df["transaction_direction"] = (
    df["transaction_direction"].fillna("Not classified")
)

df["transaction_category"] = (
    df["transaction_category"].fillna("Not classified")
)

df["status"] = (
    df["status"].fillna("Unknown")
)

df["invoice_number"] = (
    df["invoice_number"].fillna("Not captured")
)

# -----------------------------------------
# REPORT FILTERS
# -----------------------------------------

st.subheader("Report Filters")

col1, col2, col3 = st.columns(3)

with col1:

    available_statuses = sorted(
        df["status"].unique().tolist()
    )

    selected_statuses = st.multiselect(
        "Workflow Status",
        options=available_statuses,
        default=available_statuses
    )

with col2:

    available_directions = sorted(
        df["transaction_direction"].unique().tolist()
    )

    selected_directions = st.multiselect(
        "Transaction Direction",
        options=available_directions,
        default=available_directions
    )

with col3:

    available_categories = sorted(
        df["transaction_category"].unique().tolist()
    )

    selected_categories = st.multiselect(
        "Transaction Category",
        options=available_categories,
        default=available_categories
    )

# -----------------------------------------
# APPLY FILTERS
# -----------------------------------------

filtered_df = df[
    df["status"].isin(selected_statuses)
    & df["transaction_direction"].isin(selected_directions)
    & df["transaction_category"].isin(selected_categories)
].copy()

# -----------------------------------------
# REPORT PERIOD
# -----------------------------------------

dated_records = filtered_df[
    filtered_df["invoice_date_parsed"].notna()
]

if not dated_records.empty:

    minimum_date = (
        dated_records["invoice_date_parsed"].min().date()
    )

    maximum_date = (
        dated_records["invoice_date_parsed"].max().date()
    )

    if minimum_date == maximum_date:
        start_date = minimum_date
        end_date = maximum_date

        st.caption(
            f"Available invoice date: {minimum_date}"
        )

    else:

        selected_dates = st.date_input(
            "Invoice Date Range",
            value=(minimum_date, maximum_date),
            min_value=minimum_date,
            max_value=maximum_date
        )

        if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:

            start_date, end_date = selected_dates

            filtered_df = filtered_df[
                (
                    filtered_df["invoice_date_parsed"].isna()
                )
                |
                (
                    (filtered_df["invoice_date_parsed"].dt.date >= start_date)
                    &
                    (filtered_df["invoice_date_parsed"].dt.date <= end_date)
                )
            ]

        else:
            st.info("Select both a start date and an end date.")

else:
    st.caption(
        "No valid invoice dates are available for date filtering."
    )

st.divider()

# -----------------------------------------
# REPORT SUMMARY
# -----------------------------------------

st.subheader("Financial Summary")

total_invoices = len(filtered_df)

total_subtotal = filtered_df["subtotal"].sum()

total_vat = filtered_df["vat_amount"].sum()

total_amount = filtered_df["total_amount"].sum()

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric(
        "Invoice Records",
        total_invoices
    )

with col2:
    st.metric(
        "Total Subtotal",
        f"R {total_subtotal:,.2f}"
    )

with col3:
    st.metric(
        "Total VAT",
        f"R {total_vat:,.2f}"
    )

with col4:
    st.metric(
        "Total Invoice Value",
        f"R {total_amount:,.2f}"
    )

st.caption(
    "Financial totals represent the sum of recorded invoice values "
    "within the selected report filters."
)

st.divider()

# -----------------------------------------
# WORKFLOW STATUS ANALYSIS
# -----------------------------------------

st.subheader("Invoice Processing Analysis")

if not filtered_df.empty:

    status_summary = (
        filtered_df["status"]
        .value_counts()
        .rename_axis("Workflow Status")
        .reset_index(name="Invoice Count")
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Invoices by Workflow Status**")

        st.bar_chart(
            status_summary,
            x="Workflow Status",
            y="Invoice Count"
        )

    with col2:

        st.markdown("**Workflow Status Breakdown**")

        st.dataframe(
            status_summary,
            width="stretch",
            hide_index=True
        )

else:

    st.info(
        "No records match the selected reporting filters."
    )

st.divider()

# -----------------------------------------
# TRANSACTION ANALYSIS
# -----------------------------------------

st.subheader("Transaction Analysis")

if not filtered_df.empty:

    direction_summary = (
        filtered_df
        .groupby("transaction_direction", as_index=False)
        .agg(
            Invoice_Count=("invoice_number", "count"),
            Total_Amount=("total_amount", "sum")
        )
    )

    category_summary = (
        filtered_df
        .groupby("transaction_category", as_index=False)
        .agg(
            Invoice_Count=("invoice_number", "count"),
            Total_Amount=("total_amount", "sum")
        )
    )

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Transaction Direction**")

        st.dataframe(
            direction_summary.rename(columns={
                "transaction_direction": "Direction",
                "Invoice_Count": "Invoice Count",
                "Total_Amount": "Total Amount (ZAR)"
            }),
            width="stretch",
            hide_index=True
        )

    with col2:

        st.markdown("**Transaction Category**")

        st.dataframe(
            category_summary.rename(columns={
                "transaction_category": "Transaction Category",
                "Invoice_Count": "Invoice Count",
                "Total_Amount": "Total Amount (ZAR)"
            }),
            width="stretch",
            hide_index=True
        )

st.divider()

# -----------------------------------------
# SUPPLIER ANALYSIS
# -----------------------------------------

st.subheader("Supplier Analysis")

if not filtered_df.empty:

    supplier_summary = (
        filtered_df
        .groupby("supplier_name", as_index=False)
        .agg(
            Invoice_Count=("invoice_number", "count"),
            Total_Amount=("total_amount", "sum"),
            Total_VAT=("vat_amount", "sum")
        )
        .sort_values(
            by="Total_Amount",
            ascending=False
        )
    )

    supplier_summary = supplier_summary.rename(columns={
        "supplier_name": "Supplier",
        "Invoice_Count": "Invoice Count",
        "Total_Amount": "Total Amount (ZAR)",
        "Total_VAT": "VAT Amount (ZAR)"
    })

    st.dataframe(
        supplier_summary,
        width="stretch",
        hide_index=True
    )

st.divider()

# -----------------------------------------
# DETAILED REPORT REGISTER
# -----------------------------------------

st.subheader("Detailed Invoice Report")

report_columns = [
    "invoice_number",
    "supplier_name",
    "invoice_date",
    "transaction_direction",
    "transaction_category",
    "subtotal",
    "vat_amount",
    "total_amount",
    "status"
]

report_df = filtered_df[report_columns].copy()

report_df = report_df.rename(columns={
    "invoice_number": "Invoice Number",
    "supplier_name": "Supplier",
    "invoice_date": "Invoice Date",
    "transaction_direction": "Direction",
    "transaction_category": "Transaction Category",
    "subtotal": "Subtotal (ZAR)",
    "vat_amount": "VAT (ZAR)",
    "total_amount": "Total Amount (ZAR)",
    "status": "Workflow Status"
})

st.dataframe(
    report_df,
    width="stretch",
    hide_index=True
)

st.divider()

# -----------------------------------------
# REPORT EXPORTS
# -----------------------------------------

st.subheader("Download Reports")

if not filtered_df.empty:

    export_df = report_df.copy()

    csv_data = export_df.to_csv(
        index=False
    ).encode("utf-8-sig")

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            label="Download CSV Report",
            data=csv_data,
            file_name="matrix_motors_invoice_report.csv",
            mime="text/csv"
        )

    with col2:

        excel_buffer = BytesIO()

        with pd.ExcelWriter(
            excel_buffer,
            engine="openpyxl"
        ) as writer:

            export_df.to_excel(
                writer,
                sheet_name="Invoice Register",
                index=False
            )

            status_summary.to_excel(
                writer,
                sheet_name="Workflow Summary",
                index=False
            )

            if "direction_summary" in locals():
                direction_summary.to_excel(
                    writer,
                    sheet_name="Transaction Direction",
                    index=False
                )

            if "category_summary" in locals():
                category_summary.to_excel(
                    writer,
                    sheet_name="Transaction Category",
                    index=False
                )

            if "supplier_summary" in locals():
                supplier_summary.to_excel(
                    writer,
                    sheet_name="Supplier Analysis",
                    index=False
                )

        excel_buffer.seek(0)

        st.download_button(
            label="Download Excel Report",
            data=excel_buffer.getvalue(),
            file_name="matrix_motors_management_report.xlsx",
            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            )
        )

else:

    st.info(
        "No invoice records are available for export "
        "under the selected filters."
    )

# -----------------------------------------
# PAGE FOOTER
# -----------------------------------------

st.divider()

st.caption(
    "MATRIX MOTORS | Management Reporting and Financial Analysis"
)
