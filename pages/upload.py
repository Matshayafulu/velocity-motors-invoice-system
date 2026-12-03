
import streamlit as st
from pathlib import Path
import hashlib
import uuid
from modules.utilities.style import apply_custom_style 
# Page configuration
st.set_page_config(
    page_title="Upload Invoice",
    page_icon="📤",
    layout="wide"
)
apply_custom_style()


# Storage location
UPLOAD_FOLDER = Path("data/invoices")
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)

# Maximum file size: 10 MB
MAX_FILE_SIZE = 10 * 1024 * 1024

# Page heading
st.title("📤 Upload Invoice")

st.write(
    "Upload an invoice in PDF, PNG or JPG format. "
    "The original file will be stored for processing."
)

st.divider()

# File uploader
uploaded_file = st.file_uploader(
    "Choose an invoice",
    type=["pdf", "png", "jpg", "jpeg"],
    help="Maximum file size: 10 MB"
)

if uploaded_file is not None:

    # Display file information
    st.subheader("File Information")

    st.write("File name:", uploaded_file.name)
    st.write("File size:", f"{uploaded_file.size / 1024:.2f} KB")
    st.write("File type:", uploaded_file.type)

    # Check file size
    if uploaded_file.size > MAX_FILE_SIZE:

        st.error("File is too large. Maximum allowed size is 10 MB.")

    elif uploaded_file.size == 0:

        st.error("The uploaded file is empty.")

    else:

        # Read file contents
        file_bytes = uploaded_file.getvalue()

        # Generate a unique fingerprint for the file
        file_hash = hashlib.sha256(file_bytes).hexdigest()

        # Check for duplicate files
        duplicate_found = False

        for existing_file in UPLOAD_FOLDER.iterdir():

            if existing_file.is_file():

                existing_hash = hashlib.sha256(
                    existing_file.read_bytes()
                ).hexdigest()

                if existing_hash == file_hash:
                    duplicate_found = True
                    break

        if duplicate_found:

            st.warning("This invoice has already been uploaded.")

        else:

            if st.button("Save Invoice", type="primary"):

                # Generate a unique filename
                extension = Path(uploaded_file.name).suffix.lower()

                unique_filename = (
                    f"{uuid.uuid4().hex}{extension}"
                )

                save_path = UPLOAD_FOLDER / unique_filename

                # Save original invoice
                save_path.write_bytes(file_bytes)

                st.success("Invoice uploaded and saved successfully!")

                st.write("Stored file:", unique_filename)

                st.info(
                    "Your invoice is now ready for the extraction stage."
                )

st.divider()

st.caption("AI Invoice Processing System | Invoice Upload Module")
