
import sqlite3
import json
from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


# Database location
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE_FOLDER = PROJECT_ROOT / "database"
DATABASE_FOLDER.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_FOLDER / "matrix_motors.db"


@contextmanager
def get_connection():
    """Open and safely close a database connection."""
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def initialise_database():
    """Create the invoice and audit trail tables."""

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                invoice_id TEXT PRIMARY KEY,
                original_filename TEXT NOT NULL,
                stored_filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                file_hash TEXT NOT NULL UNIQUE,

                extracted_text TEXT,
                structured_data TEXT,

                supplier_name TEXT,
                supplier_vat_number TEXT,
                invoice_number TEXT,
                invoice_date TEXT,
                description TEXT,
                quantity REAL,
                subtotal REAL,
                vat_amount REAL,
                total_amount REAL,

                transaction_direction TEXT,
                transaction_category TEXT,

                status TEXT NOT NULL,
                queue TEXT NOT NULL,

                uploaded_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,

                approval_decision TEXT,
                approval_reason TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_log (
                event_id INTEGER PRIMARY KEY AUTOINCREMENT,
                invoice_id TEXT NOT NULL,
                event_type TEXT NOT NULL,
                actor TEXT NOT NULL,
                details TEXT,
                timestamp TEXT NOT NULL,
                FOREIGN KEY (invoice_id)
                    REFERENCES invoices(invoice_id)
            )
        """)


def save_invoice(invoice):
    """Save a newly received invoice."""

    with get_connection() as connection:

        connection.execute("""
            INSERT INTO invoices (
                invoice_id,
                original_filename,
                stored_filename,
                file_path,
                file_hash,
                extracted_text,
                structured_data,
                status,
                queue,
                uploaded_at,
                updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            invoice["invoice_id"],
            invoice["original_filename"],
            invoice["stored_filename"],
            invoice["file_path"],
            invoice["file_hash"],
            invoice.get("extracted_text", ""),
            json.dumps(invoice.get("structured_data", {})),
            invoice["status"],
            invoice["queue"],
            invoice["uploaded_at"],
            invoice["updated_at"]
        ))

        save_audit_events(connection, invoice)


def save_audit_events(connection, invoice):
    """Persist audit events associated with an invoice."""

    for event in invoice.get("audit_trail", []):

        connection.execute("""
            INSERT INTO audit_log (
                invoice_id,
                event_type,
                actor,
                details,
                timestamp
            )
            VALUES (?, ?, ?, ?, ?)
        """, (
            invoice["invoice_id"],
            event["event"],
            event["actor"],
            event.get("details", ""),
            event["timestamp"]
        ))


def update_invoice(invoice):
    """Update invoice data and workflow status."""

    now = datetime.now(timezone.utc).isoformat()

    with get_connection() as connection:

        connection.execute("""
            UPDATE invoices
            SET
                extracted_text = ?,
                structured_data = ?,
                supplier_name = ?,
                supplier_vat_number = ?,
                invoice_number = ?,
                invoice_date = ?,
                description = ?,
                quantity = ?,
                subtotal = ?,
                vat_amount = ?,
                total_amount = ?,
                transaction_direction = ?,
                transaction_category = ?,
                status = ?,
                queue = ?,
                approval_decision = ?,
                approval_reason = ?,
                updated_at = ?
            WHERE invoice_id = ?
        """, (
            invoice.get("extracted_text", ""),
            json.dumps(invoice.get("structured_data", {})),
            invoice.get("supplier_name"),
            invoice.get("supplier_vat_number"),
            invoice.get("invoice_number"),
            invoice.get("invoice_date"),
            invoice.get("description"),
            invoice.get("quantity"),
            invoice.get("subtotal"),
            invoice.get("vat_amount"),
            invoice.get("total_amount"),
            invoice.get("transaction_direction"),
            invoice.get("transaction_category"),
            invoice["status"],
            invoice["queue"],
            invoice.get("approval_decision"),
            invoice.get("approval_reason"),
            now,
            invoice["invoice_id"]
        ))

        save_audit_events(connection, invoice)


def get_invoice(invoice_id):
    """Retrieve one invoice by its ID."""

    with get_connection() as connection:

        result = connection.execute(
            "SELECT * FROM invoices WHERE invoice_id = ?",
            (invoice_id,)
        ).fetchone()

        if result is None:
            return None

        invoice = dict(result)
        invoice["structured_data"] = json.loads(
            invoice["structured_data"] or "{}"
        )

        return invoice


def get_all_invoices():
    """Retrieve all invoices, newest first."""

    with get_connection() as connection:

        results = connection.execute("""
            SELECT * FROM invoices
            ORDER BY uploaded_at DESC
        """).fetchall()

        invoices = []

        for result in results:
            invoice = dict(result)
            invoice["structured_data"] = json.loads(
                invoice["structured_data"] or "{}"
            )
            invoices.append(invoice)

        return invoices


def find_duplicate_by_hash(file_hash):
    """Find an exact duplicate using its SHA-256 fingerprint."""

    with get_connection() as connection:

        result = connection.execute("""
            SELECT invoice_id, original_filename, status
            FROM invoices
            WHERE file_hash = ?
        """, (file_hash,)).fetchone()

        return dict(result) if result else None


def find_duplicate_by_invoice_number(supplier_name, invoice_number):
    """Find a possible business-level duplicate."""

    with get_connection() as connection:

        result = connection.execute("""
            SELECT invoice_id, supplier_name, invoice_number, status
            FROM invoices
            WHERE LOWER(TRIM(supplier_name)) = LOWER(TRIM(?))
            AND LOWER(TRIM(invoice_number)) = LOWER(TRIM(?))
        """, (supplier_name, invoice_number)).fetchone()

        return dict(result) if result else None


def get_audit_trail(invoice_id):
    """Retrieve an invoice's audit history."""

    with get_connection() as connection:

        results = connection.execute("""
            SELECT event_type, actor, details, timestamp
            FROM audit_log
            WHERE invoice_id = ?
            ORDER BY timestamp ASC, event_id ASC
        """, (invoice_id,)).fetchall()

        return [dict(row) for row in results]
