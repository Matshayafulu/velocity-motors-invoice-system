
from datetime import datetime, timezone

WORKFLOW_STAGES = [
    "RECEIVED",
    "CAPTURE",
    "VERIFICATION",
    "DUPLICATE_CHECK",
    "APPROVAL",
    "COMPLETED"
]

EXCEPTION_STATES = [
    "NEEDS_CORRECTION",
    "DUPLICATE_FLAGGED",
    "REJECTED"
]

WORKFLOW_QUEUES = {
    "RECEIVED": "INCOMING_QUEUE",
    "CAPTURE": "CAPTURE_QUEUE",
    "VERIFICATION": "VERIFICATION_QUEUE",
    "DUPLICATE_CHECK": "DUPLICATE_CHECK_QUEUE",
    "APPROVAL": "APPROVAL_QUEUE",
    "COMPLETED": "COMPLETED_QUEUE",
    "NEEDS_CORRECTION": "CORRECTION_QUEUE",
    "DUPLICATE_FLAGGED": "DUPLICATE_REVIEW_QUEUE",
    "REJECTED": "REJECTED_QUEUE"
}

ALLOWED_TRANSITIONS = {
    "RECEIVED": ["CAPTURE"],
    "CAPTURE": ["VERIFICATION"],
    "VERIFICATION": ["DUPLICATE_CHECK", "NEEDS_CORRECTION"],
    "DUPLICATE_CHECK": ["APPROVAL", "DUPLICATE_FLAGGED"],
    "DUPLICATE_FLAGGED": ["APPROVAL", "REJECTED"],
    "APPROVAL": ["COMPLETED", "NEEDS_CORRECTION", "REJECTED"],
    "NEEDS_CORRECTION": ["CAPTURE"],
    "REJECTED": [],
    "COMPLETED": []
}


def log_event(invoice, event_type, actor, details=""):
    if "audit_trail" not in invoice:
        invoice["audit_trail"] = []

    invoice["audit_trail"].append({
        "event": event_type,
        "actor": actor,
        "details": details,
        "timestamp": datetime.now(timezone.utc).isoformat()
    })


def transition_invoice(invoice, new_state, actor="System", reason=""):
    current_state = invoice.get("status", "RECEIVED")

    allowed_states = ALLOWED_TRANSITIONS.get(current_state, [])

    if new_state not in allowed_states:
        raise ValueError(
            f"Invalid transition: {current_state} -> {new_state}"
        )

    if new_state in ["REJECTED", "NEEDS_CORRECTION"] and not reason.strip():
        raise ValueError("A reason is required for this action.")

    previous_state = current_state
    invoice["status"] = new_state
    invoice["queue"] = WORKFLOW_QUEUES[new_state]

    log_event(
        invoice,
        "STATE_CHANGED",
        actor,
        f"{previous_state} -> {new_state}. {reason}"
    )

    return invoice


def reject_invoice(invoice, actor, reason):
    if invoice.get("status") not in ["APPROVAL", "DUPLICATE_FLAGGED"]:
        raise ValueError("Invoice cannot be rejected at this stage.")

    if not reason.strip():
        raise ValueError("Please provide a rejection reason.")

    return transition_invoice(
        invoice,
        "REJECTED",
        actor=actor,
        reason=reason
    )


def get_workflow_progress(invoice):
    status = invoice.get("status", "RECEIVED")

    if status in EXCEPTION_STATES:
        return {
            "stage": status,
            "progress": None,
            "exception": True
        }

    stage_index = WORKFLOW_STAGES.index(status)

    return {
        "stage": status,
        "progress": (stage_index + 1) / len(WORKFLOW_STAGES),
        "exception": False
    }


def get_invoice_queue(invoice):
    status = invoice.get("status", "RECEIVED")
    return WORKFLOW_QUEUES.get(status, "UNASSIGNED_QUEUE")
