# app/graph/workflow.py
from langgraph.graph import StateGraph, END
from app.graph.state import InvoiceState
from app.graph.nodes import (
    parse_email_attachment,
    extract_invoice_fields,
    validate_invoice,
    save_to_database,
    send_success_notification,
    send_review_request,
)


def should_review(state: InvoiceState) -> str:
    """Conditional router - decide whether to proceed or send for review."""
    if state.needs_review or state.is_suspicious:
        return "review"
    if state.is_valid:
        return "save"
    return "review"


def should_notify(state: InvoiceState) -> str:
    """Conditional router - decide what notification to send."""
    if state.saved and state.is_valid:
        return "notify_success"
    else:
        return "notify_review"


# Create the workflow graph
workflow = StateGraph(InvoiceState)

# Add nodes
workflow.add_node("parse_attachment", parse_email_attachment)
workflow.add_node("extract_fields", extract_invoice_fields)
workflow.add_node("validate", validate_invoice)
workflow.add_node("save_db", save_to_database)
workflow.add_node("notify_success", send_success_notification)
workflow.add_node("notify_review", send_review_request)

# Add edges (transitions)
# Main flow
workflow.add_edge("parse_attachment", "extract_fields")
workflow.add_edge("extract_fields", "validate")

# Conditional routing after validation
workflow.add_conditional_edges(
    "validate",
    should_review,
    {
        "save": "save_db",
        "review": "notify_review",
    }
)

# After saving
workflow.add_edge("save_db", "notify_success")

# End states
workflow.add_edge("notify_success", END)
workflow.add_edge("notify_review", END)

# Set entry point
workflow.set_entry_point("parse_attachment")

# Compile the workflow
invoice_workflow = workflow.compile()