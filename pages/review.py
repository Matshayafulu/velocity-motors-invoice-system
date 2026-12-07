
import re
import streamlit as st
from datetime import datetime

from modules.utilities.style import apply_custom_style
from modules.database.manager import (
    initialise_database,
    get_all_invoices,
    update_invoice,
    find_duplicate_by_invoice_number
)
from modules.utilities.workflow import (
    log_event,
    transition_invoice,
    reject_invoice
)

# =========================================================
# CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="MATRIX MOTORS | Invoice Review",
    layout="wide"
)

apply_custom_style()
initialise_database()

VAT_RATE = 0.15
TOLERANCE = 0.01

REVIEW_STATUSES = [
    "VERIFICATION",
    "NEEDS_CORRECTION",
    "APPROVAL",
    "DUPLICATE_FLAGGED"
]

# =========================================================
# VALIDATION FUNCTIONS
# =========================================================

def validate_invoice_date(value):
    if not value:
        return False

    formats = [
        "%Y-%m-%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d %B %Y",
        "%d %b %Y"
    ]

    for date_format in formats:
        try:
            datetime.strptime(str(value).strip(), date_format)
            return True
        except ValueError:
            continue

    return False


def validate_vat_registration(value):
    if not value:
        return False

    cleaned = re.sub(r"[\s-]", "", str(value))
    return cleaned.isdigit() and len(cleaned) == 10


def validate_financial_values(subtotal, vat, total):
    errors = []

    if subtotal <= 0:
        errors.append("Subtotal must be greater than zero.")

    if vat < 0:
        errors.append("VAT cannot be negative.")

    if total <= 0:
        errors.append("Total amount must be greater than zero.")

    if abs(round(subtotal + vat, 2) - round(total, 2)) > TOLERANCE:
        errors.append(
            "Subtotal plus VAT does not equal the invoice total."
        )

    return errors


# =========================================================
# LOAD INVOICES
# =========================================================

st.title("Invoice Verification and Approval")

st.caption(
    "Review extracted invoice information, correct errors "
    "and record approval decisions."
)

st.divider()

try:
    invoices = get_all_invoices()
except Exception as error:
    st.error("Could not retrieve invoice records.")
    st.exception(error)
    st.stop()

review_invoices = [
    item for item in invoices
    if item.get("status") in REVIEW_STATUSES
]

if not review_invoices:
    st.info("There are no invoices awaiting review.")
    st.stop()

invoice_options = {}

for item in review_invoices:
    label = (
        f"{item.get('invoice_number') or item.get('original_filename')} "
        f"| {item.get('supplier_name') or 'Supplier not captured'} "
        f"| {item.get('status')}"
    )
    invoice_options[label] = item

selected_label = st.selectbox(
    "Select an invoice to review",
    list(invoice_options.keys())
)

invoice = dict(invoice_options[selected_label])
structured_data = invoice.get("structured_data") or {}
current_status = invoice.get("status")

# =========================================================
# INVOICE INFORMATION
# =========================================================

st.divider()
st.subheader("Invoice Record")

col1, col2, col3 = st.columns(3)

with col1:
    st.write("**Original document**")
    st.write(invoice.get("original_filename", "Not available"))

with col2:
    st.write("**Invoice reference**")
    st.write(invoice.get("invoice_id", "Not available"))

with col3:
    st.write("**Current status**")
    st.write(current_status)

# =========================================================
# APPROVAL WORKFLOW
# =========================================================

if current_status in ["APPROVAL", "DUPLICATE_FLAGGED"]:

    st.divider()
    st.subheader("Approval Decision")

    if current_status == "DUPLICATE_FLAGGED":
        st.warning(
            "This invoice has been identified as a possible duplicate. "
            "Check the duplicate record before making a decision."
        )

    with st.form("approval_form"):

        decision = st.radio(
            "Select a decision",
            ["Approve", "Return for Correction", "Reject"],
            horizontal=True
        )

        reason = st.text_area("Decision notes")

        approval_submitted = st.form_submit_button(
            "Record Decision",
            type="primary"
        )

    if approval_submitted:

        try:
            if decision == "Approve":

                invoice["approval_decision"] = "APPROVED"
                invoice["approval_reason"] = reason

                transition_invoice(
                    invoice,
                    "COMPLETED",
                    actor="Reviewer",
                    reason=reason or "Invoice approved."
                )

            elif decision == "Return for Correction":

                if not reason.strip():
                    st.error("Please provide a reason.")
                    st.stop()

                invoice["approval_decision"] = "RETURNED"
                invoice["approval_reason"] = reason

                transition_invoice(
                    invoice,
                    "NEEDS_CORRECTION",
                    actor="Reviewer",
                    reason=reason
                )

            else:

                if not reason.strip():
                    st.error("Please provide a rejection reason.")
                    st.stop()

                invoice["approval_decision"] = "REJECTED"
                invoice["approval_reason"] = reason

                reject_invoice(
                    invoice,
                    actor="Reviewer",
                    reason=reason
                )

            log_event(
                invoice,
                "APPROVAL_DECISION_RECORDED",
                "Reviewer",
                f"{decision}: {reason}"
            )

            update_invoice(invoice)

            st.success("Decision recorded successfully.")
            st.rerun()

        except Exception as error:
            st.error("Could not record the approval decision.")
            st.exception(error)

    st.stop()

# =========================================================
# OCR EXTRACTION CHECK
# =========================================================

st.divider()
st.subheader("Document Extraction")

extracted_text = invoice.get("extracted_text", "")

ocr_failed = (
    not extracted_text
    or not str(extracted_text).strip()
)

if ocr_failed:
    st.warning(
        "OCR EXTRACTION FAILURE: No readable extracted text was "
        "found for this invoice. Manually verify the document "
        "and enter the information below."
    )

    invoice["ocr_exception"] = True
else:
    st.success("Extracted document text is available.")
    invoice["ocr_exception"] = False

    with st.expander("View extracted document text"):
        st.text(str(extracted_text))

# =========================================================
# REVIEW FORM
# =========================================================

st.divider()
st.subheader("Extracted Invoice Information")

st.caption(
    "Check the extracted values against the original invoice. "
    "Correct missing or inaccurate information."
)

with st.form("invoice_review_form"):

    col1, col2 = st.columns(2)

    with col1:

        supplier_name = st.text_input(
            "Supplier Name",
            value=str(structured_data.get("supplier_name") or "")
        )

        supplier_vat_number = st.text_input(
            "Supplier VAT Registration Number",
            value=str(structured_data.get("supplier_vat_number") or "")
        )

        invoice_number = st.text_input(
            "Invoice Number",
            value=str(structured_data.get("invoice_number") or "")
        )

        invoice_date = st.text_input(
            "Invoice Date",
            value=str(structured_data.get("invoice_date") or "")
        )

        description = st.text_area(
            "Description",
            value=str(structured_data.get("description") or "")
        )

    with col2:

        quantity = st.number_input(
            "Quantity",
            min_value=0.0,
            value=float(structured_data.get("quantity") or 0),
            step=1.0
        )

        subtotal = st.number_input(
            "Subtotal (ZAR)",
            min_value=0.0,
            value=float(structured_data.get("subtotal") or 0),
            step=100.0
        )

        vat_amount = st.number_input(
            "VAT Amount (ZAR)",
            min_value=0.0,
            value=float(structured_data.get("vat_amount") or 0),
            step=10.0
        )

        total_amount = st.number_input(
            "Total Amount (ZAR)",
            min_value=0.0,
            value=float(structured_data.get("total_amount") or 0),
            step=100.0
        )

    st.divider()
    st.subheader("Transaction Classification")

    directions = ["INBOUND", "OUTBOUND", "RETURN"]

    categories = [
        "ASSET_TRANSACTION",
        "PURCHASE_OF_GOODS_SERVICES"
    ]

    saved_direction = structured_data.get("transaction_direction")
    saved_category = structured_data.get("transaction_category")

    direction_index = (
        directions.index(saved_direction)
        if saved_direction in directions else 0
    )

    category_index = (
        categories.index(saved_category)
        if saved_category in categories else 0
    )

    col3, col4 = st.columns(2)

    with col3:
        transaction_direction = st.selectbox(
            "Transaction Direction",
            directions,
            index=direction_index
        )

    with col4:
        transaction_category = st.selectbox(
            "Transaction Category",
            categories,
            index=category_index
        )

    reviewer_notes = st.text_area("Reviewer Notes")

    submitted = st.form_submit_button(
        "Validate Invoice",
        type="primary"
    )

# =========================================================
# RUN ALL SIX EXCEPTION CHECKS
# =========================================================

if submitted:

    errors = []
    warnings = []

    # 1. MISSING MANDATORY INFORMATION

    mandatory_fields = {
        "Supplier name": supplier_name,
        "Invoice number": invoice_number,
        "Invoice date": invoice_date,
        "Description": description
    }

    for field, value in mandatory_fields.items():
        if not str(value).strip():
            errors.append(f"Missing mandatory information: {field}.")

    if subtotal <= 0:
        errors.append("Subtotal must be greater than zero.")

    if total_amount <= 0:
        errors.append("Total amount must be greater than zero.")

    # 2. INVALID VAT REGISTRATION DETAILS

    if supplier_vat_number.strip():

        if not validate_vat_registration(supplier_vat_number):
            errors.append(
                "Invalid South African VAT registration number format. "
                "A VAT number must contain exactly 10 digits."
            )

    elif vat_amount > 0:

        errors.append(
            "VAT has been charged, but the supplier VAT registration "
            "number is missing. Verify the supplier details."
        )

    # 3. INVALID INVOICE DATE

    if invoice_date.strip() and not validate_invoice_date(invoice_date):
        errors.append(
            "Invalid invoice date. Check the date on the original document."
        )

    # 4. INCORRECT VAT CALCULATION
    # Standard-rated South African VAT = 15%.

    if vat_amount > 0 and subtotal > 0:

        expected_vat = round(subtotal * VAT_RATE, 2)

        if abs(expected_vat - vat_amount) > TOLERANCE:

            errors.append(
                f"Incorrect VAT calculation. Standard-rated VAT "
                f"should be 15% (R{expected_vat:.2f}), but the "
                f"invoice contains R{vat_amount:.2f}. "
                f"Check the original invoice."
            )

    # 5. INCONSISTENT SUBTOTAL AND TOTAL

    errors.extend(
        validate_financial_values(
            subtotal,
            vat_amount,
            total_amount
        )
    )

    # 6. DUPLICATE INVOICE DETECTION

    duplicate_record = None

    if supplier_name.strip() and invoice_number.strip():

        try:
            duplicate_record = find_duplicate_by_invoice_number(
                supplier_name,
                invoice_number
            )

            if duplicate_record:

                existing_id = duplicate_record.get("invoice_id")
                current_id = invoice.get("invoice_id")

                # Do not compare an invoice against itself.
                if existing_id != current_id:

                    errors.append(
                        "POSSIBLE DUPLICATE: Another invoice exists "
                        "with the same supplier name and invoice number. "
                        f"Existing invoice reference: {existing_id}."
                    )

        except Exception as error:
            errors.append(
                "Duplicate verification could not be completed. "
                "The invoice cannot proceed until this check succeeds."
            )
            st.error(f"Duplicate check error: {error}")

    # OCR FAILURE EXCEPTION

    if ocr_failed:
        warnings.append(
            "OCR extraction failed. Invoice information must be "
            "manually checked against the original document."
        )

    # =====================================================
    # SAVE REVIEWED DATA
    # =====================================================

    structured_data.update({
        "supplier_name": supplier_name.strip(),
        "supplier_vat_number": supplier_vat_number.strip(),
        "invoice_number": invoice_number.strip(),
        "invoice_date": invoice_date.strip(),
        "description": description.strip(),
        "quantity": quantity,
        "subtotal": subtotal,
        "vat_amount": vat_amount,
        "total_amount": total_amount,
        "transaction_direction": transaction_direction,
        "transaction_category": transaction_category
    })

    invoice["structured_data"] = structured_data

    for field, value in structured_data.items():
        invoice[field] = value

    invoice["ocr_exception"] = ocr_failed

    # =====================================================
    # DISPLAY RESULTS
    # =====================================================

    st.divider()
    st.subheader("Validation Results")

    for warning in warnings:
        st.warning(warning)

    for error in errors:
        st.error(error)

    # =====================================================
    # FAILED VALIDATION
    # =====================================================

    if errors:

        if current_status == "VERIFICATION":

            transition_invoice(
                invoice,
                "NEEDS_CORRECTION",
                actor="Reviewer",
                reason="; ".join(errors)
            )

        log_event(
            invoice,
            "VALIDATION_FAILED",
            "Reviewer",
            "; ".join(errors)
        )

        update_invoice(invoice)

        st.error(
            "Invoice failed validation. It has been saved "
            "and requires correction before proceeding."
        )

    # =====================================================
    # SUCCESSFUL VALIDATION
    # =====================================================

    else:

        if reviewer_notes.strip():
            log_event(
                invoice,
                "REVIEWER_NOTES_ADDED",
                "Reviewer",
                reviewer_notes.strip()
            )

        if ocr_failed:
            log_event(
                invoice,
                "OCR_MANUAL_REVIEW",
                "Reviewer",
                "OCR extraction failed. Invoice data was manually "
                "checked and entered by the reviewer."
            )

        if current_status == "NEEDS_CORRECTION":

            transition_invoice(
                invoice,
                "CAPTURE",
                actor="Reviewer",
                reason="Corrected invoice resubmitted."
            )

            transition_invoice(
                invoice,
                "VERIFICATION",
                actor="Reviewer",
                reason="Invoice resubmitted for verification."
            )

        transition_invoice(
            invoice,
            "DUPLICATE_CHECK",
            actor="Reviewer",
            reason="Invoice passed verification."
        )

        log_event(
            invoice,
            "VALIDATION_PASSED",
            "Reviewer",
            "All verification checks passed."
        )

        update_invoice(invoice)

        st.success(
            "Invoice passed verification and has moved "
            "to duplicate checking."
        )

        st.rerun()

# =========================================================
# FOOTER
# =========================================================

st.divider()

st.caption(
    "MATRIX MOTORS | Invoice Verification and Approval"
)
