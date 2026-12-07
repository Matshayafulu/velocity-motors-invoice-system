
import streamlit as st
from pathlib import Path
import hashlib
import uuid
import json
from datetime import datetime, timezone

from modules.utilities.style import apply_custom_style
from modules.extraction.ocr import extract_text
from modules.extraction.ai_parser import structure_invoice_data
from modules.database.manager import (
    initialise_database,
    save_invoice,
    find_duplicate_by_hash
)
from modules.utilities.workflow import (
    log_event,
    transition_invoice,
    get_invoice_queue
)

# -----------------------------------------
# PAGE CONFIGURATION
# -----------------------------------------

st.set_page_config(
    page_title="MATRIX MOTORS | Invoice Intake",
    page_icon=None,
    layout="wide"
)

apply_custom_style()

# -----------------------------------------
# INITIALISE DATABASE AND STORAGE
# -----------------------------------------

initialise_database()

PROJECT_ROOT = Path(__file__).resolve().parents[1]
UPLOAD_FOLDER = PROJECT_ROOT / "data" / "invoices"
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

MAX_FILE_SIZE = 10 * 1024 * 1024

# -----------------------------------------
# PAGE HEADER
# -----------------------------------------

st.title("Invoice Intake")

st.subheader("Document Upload and Data Capture")

st.caption(
    "Receive invoice documents, extract their content "
    "and structure invoice information using artificial intelligence."
)

st.divider()

# -----------------------------------------
# FILE UPLOAD
# -----------------------------------------

st.subheader("Upload Invoice Document")

uploaded_file = st.file_uploader(
    "Select an invoice document",
    type=["pdf", "png", "jpg", "jpeg"],
    help="Accepted formats: PDF, PNG and JPG. Maximum size: 10 MB."
)

if uploaded_file is not None:

    st.subheader("Document Information")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.write("**File name**")
        st.write(uploaded_file.name)

    with col2:
        st.write("**File size**")
        st.write(f"{uploaded_file.size / 1024:.2f} KB")

    with col3:
        st.write("**File type**")
        st.write(uploaded_file.type or "Not identified")

    st.divider()

    # -----------------------------------------
    # FILE VALIDATION
    # -----------------------------------------

    if uploaded_file.size > MAX_FILE_SIZE:

        st.error(
            "Upload rejected. The document exceeds the "
            "maximum permitted size of 10 MB."
        )

    elif uploaded_file.size == 0:

        st.error(
            "Upload rejected. The selected document is empty."
        )

    else:

        file_bytes = uploaded_file.getvalue()

        file_hash = hashlib.sha256(file_bytes).hexdigest()

        # -----------------------------------------
        # DUPLICATE FILE CHECK
        # -----------------------------------------

        duplicate = find_duplicate_by_hash(file_hash)

        if duplicate:

            st.warning(
                "Duplicate document detected. An identical "
                "document already exists in the invoice register."
            )

            st.write(
                "Existing record:",
                duplicate.get("invoice_id", "Not available")
            )

            st.write(
                "Existing file:",
                duplicate.get("original_filename", "Not available")
            )

            st.write(
                "Current status:",
                duplicate.get("status", "Not available")
            )

        else:

            # -----------------------------------------
            # START PROCESSING
            # -----------------------------------------

            if st.button(
                "Upload and Process Invoice",
                type="primary"
            ):

                invoice_id = str(uuid.uuid4())

                extension = Path(uploaded_file.name).suffix.lower()

                unique_filename = f"{invoice_id}{extension}"

                save_path = UPLOAD_FOLDER / unique_filename

                now = datetime.now(timezone.utc).isoformat()

                invoice = {
                    "invoice_id": invoice_id,
                    "original_filename": uploaded_file.name,
                    "stored_filename": unique_filename,
                    "file_path": str(save_path),
                    "file_hash": file_hash,
                    "extracted_text": "",
                    "structured_data": {},
                    "status": "RECEIVED",
                    "queue": "INCOMING_QUEUE",
                    "uploaded_at": now,
                    "updated_at": now,
                    "audit_trail": []
                }

                try:

                    # -----------------------------------------
                    # SAVE ORIGINAL DOCUMENT
                    # -----------------------------------------

                    save_path.write_bytes(file_bytes)

                    log_event(
                        invoice,
                        "INVOICE_RECEIVED",
                        "System",
                        f"Document received: {uploaded_file.name}"
                    )

                    transition_invoice(
                        invoice,
                        "CAPTURE",
                        actor="System"
                    )

                    st.info(
                        "Document received. Invoice capture has started."
                    )

                    # -----------------------------------------
                    # OCR TEXT EXTRACTION
                    # -----------------------------------------

                    st.subheader("Document Text Extraction")

                    with st.spinner("Extracting invoice content..."):

                        uploaded_file.seek(0)

                        extracted_text = extract_text(uploaded_file)

                    if not extracted_text.strip():

                        log_event(
                            invoice,
                            "OCR_NO_TEXT",
                            "System",
                            "No readable text was extracted from the document."
                        )

                        st.error(
                            "Text extraction unsuccessful. "
                            "Check the document quality before processing again."
                        )

                    else:

                        invoice["extracted_text"] = extracted_text

                        log_event(
                            invoice,
                            "OCR_COMPLETED",
                            "System",
                            "Invoice text extracted successfully."
                        )

                        st.success("Document text extraction completed.")

                        with st.expander("View extracted document text"):
                            st.text_area(
                                "Extracted content",
                                value=extracted_text,
                                height=300,
                                disabled=True
                            )

                        # -----------------------------------------
                        # AI INVOICE DATA STRUCTURING
                        # -----------------------------------------

                        st.subheader("AI Invoice Data Structuring")

                        with st.spinner(
                            "Analysing invoice content and structuring data..."
                        ):

                            structured_data = structure_invoice_data(
                                extracted_text
                            )

                        invoice["structured_data"] = structured_data

                        # Map AI fields to database columns
                        database_fields = [
                            "supplier_name",
                            "supplier_vat_number",
                            "invoice_number",
                            "invoice_date",
                            "description",
                            "quantity",
                            "subtotal",
                            "vat_amount",
                            "total_amount",
                            "transaction_direction",
                            "transaction_category"
                        ]

                        for field in database_fields:
                            invoice[field] = structured_data.get(field)

                        log_event(
                            invoice,
                            "AI_STRUCTURING_COMPLETED",
                            "System",
                            "Invoice information structured successfully."
                        )

                        # -----------------------------------------
                        # MOVE TO VERIFICATION
                        # -----------------------------------------

                        transition_invoice(
                            invoice,
                            "VERIFICATION",
                            actor="System"
                        )

                        log_event(
                            invoice,
                            "CAPTURE_COMPLETED",
                            "System",
                            "OCR and AI data structuring completed. "
                            "Invoice moved to verification."
                        )

                        st.success(
                            "AI data structuring completed. "
                            "Invoice is ready for verification."
                        )

                        # -----------------------------------------
                        # DISPLAY STRUCTURED DATA
                        # -----------------------------------------

                        st.subheader("Structured Invoice Information")

                        display_fields = {
                            "Supplier Name": "supplier_name",
                            "Supplier VAT Number": "supplier_vat_number",
                            "Invoice Number": "invoice_number",
                            "Invoice Date": "invoice_date",
                            "Description": "description",
                            "Quantity": "quantity",
                            "Subtotal": "subtotal",
                            "VAT Amount": "vat_amount",
                            "Total Amount": "total_amount",
                            "Transaction Direction": "transaction_direction",
                            "Transaction Category": "transaction_category"
                        }

                        display_data = {}

                        for label, field in display_fields.items():
                            value = structured_data.get(field)
                            display_data[label] = (
                                value if value is not None else "Not captured"
                            )

                        st.dataframe(
                            [
                                {
                                    "Field": label,
                                    "Extracted Value": value
                                }
                                for label, value in display_data.items()
                            ],
                            width="stretch",
                            hide_index=True
                        )

                        if structured_data.get("line_items"):
                            st.subheader("Invoice Line Items")

                            st.json(structured_data["line_items"])

                except Exception as processing_error:

                    log_event(
                        invoice,
                        "PROCESSING_ERROR",
                        "System",
                        str(processing_error)
                    )

                    st.error(
                        "Invoice processing could not be completed. "
                        "The document will remain in the capture queue "
                        "where processing can be investigated."
                    )

                    with st.expander("Technical error details"):
                        st.exception(processing_error)

                finally:

                    # -----------------------------------------
                    # SAVE INVOICE RECORD AND AUDIT TRAIL
                    # -----------------------------------------

                    try:

                        invoice["queue"] = get_invoice_queue(invoice)

                        invoice["updated_at"] = (
                            datetime.now(timezone.utc).isoformat()
                        )

                        save_invoice(invoice)

                        st.caption(
                            f"Invoice reference: {invoice_id}"
                        )

                        st.caption(
                            f"Workflow status: {invoice['status']}"
                        )

                    except Exception as database_error:

                        st.error(
                            "The document was stored, but its invoice "
                            "record could not be saved to the database."
                        )

                        with st.expander("Database error details"):
                            st.exception(database_error)

st.divider()

st.caption(
    "MATRIX MOTORS | Invoice Intake and Data Capture"
)
