
import os
import json
import requests

from dotenv import load_dotenv


# Load environment variables
load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openai/gpt-4o-mini"
)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def build_invoice_prompt(extracted_text):
    """Prepare instructions for AI invoice structuring."""

    return f"""
You are an invoice data extraction assistant
for MATRIX MOTORS, a South African motor dealership.

Analyse the invoice text below and extract its information.

Return ONLY a valid JSON object.

Use this exact structure:

{{
    "supplier_name": null,
    "supplier_vat_number": null,
    "invoice_number": null,
    "invoice_date": null,
    "description": null,
    "quantity": null,
    "subtotal": null,
    "vat_amount": null,
    "total_amount": null,
    "transaction_direction": null,
    "transaction_category": null,
    "line_items": []
}}

RULES:

1. Do not invent missing information.
2. Use null when a field cannot be identified.
3. Convert monetary amounts to numbers without currency symbols.
4. Use YYYY-MM-DD for invoice dates when the date is clear.
5. Preserve supplier and invoice identification details accurately.
6. Include individual invoice items in line_items where available.
7. transaction_direction must be one of:
   INBOUND, OUTBOUND, RETURN, or null.
8. transaction_category must be one of:
   ASSET_TRANSACTION,
   PURCHASE_OF_GOODS_SERVICES,
   or null.
9. Do not assume that an invoice is VAT registered.
10. Do not calculate or change invoice totals.
11. If the document is not an invoice, do not fabricate invoice data.

INVOICE TEXT:

{extracted_text}
"""


def structure_invoice_data(extracted_text):
    """
    Send OCR text to OpenRouter and return
    structured invoice information.
    """

    if not extracted_text or not extracted_text.strip():
        raise ValueError("No extracted invoice text was provided.")

    if not OPENROUTER_API_KEY:
        raise RuntimeError(
            "OpenRouter API key is missing. "
            "Check your .env configuration."
        )

    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": OPENROUTER_MODEL,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You extract invoice information accurately. "
                    "Return valid JSON only."
                )
            },
            {
                "role": "user",
                "content": build_invoice_prompt(extracted_text)
            }
        ],
        "temperature": 0,
        "response_format": {
            "type": "json_object"
        }
    }

    try:
        response = requests.post(
            OPENROUTER_URL,
            headers=headers,
            json=payload,
            timeout=90
        )

        response.raise_for_status()

        result = response.json()

        content = result["choices"][0]["message"]["content"]

        invoice_data = json.loads(content)

        if not isinstance(invoice_data, dict):
            raise ValueError("AI returned an invalid invoice structure.")

        return invoice_data

    except requests.exceptions.Timeout as error:
        raise RuntimeError(
            "The AI request timed out. Please try again."
        ) from error

    except requests.exceptions.RequestException as error:
        raise RuntimeError(
            f"OpenRouter API request failed: {error}"
        ) from error

    except (KeyError, IndexError, TypeError, json.JSONDecodeError) as error:
        raise RuntimeError(
            "The AI response could not be interpreted as valid invoice data."
        ) from error
