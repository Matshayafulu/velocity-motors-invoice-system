
import pytesseract
import pdfplumber
from PIL import Image

# Connect Python to the installed Tesseract application
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Users\Fulufhelo.Matshaya\AppData\Local\Tesseract-OCR\tesseract.exe"
)


def extract_image_text(file):
    """Extract text from JPG and PNG invoices."""
    image = Image.open(file)
    return pytesseract.image_to_string(image).strip()


def extract_pdf_text(file):
    """Extract text from PDF invoices, using OCR when needed."""
    extracted_text = []

    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            text = page.extract_text() or ""

            if text.strip():
                extracted_text.append(text)
            else:
                image = page.to_image(resolution=300).original
                text = pytesseract.image_to_string(image)
                extracted_text.append(text)

    return "\n".join(extracted_text).strip()


def extract_text(file):
    """Extract text according to the uploaded invoice format."""
    filename = file.name.lower()

    if filename.endswith((".png", ".jpg", ".jpeg")):
        return extract_image_text(file)

    elif filename.endswith(".pdf"):
        return extract_pdf_text(file)

    else:
        raise ValueError("Unsupported file format. Please upload PDF, JPG or PNG.")
