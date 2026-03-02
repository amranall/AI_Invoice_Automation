# app/graph/nodes.py
from typing import Optional
import logging
from app.graph.state import InvoiceState
from app.services.invoice_parser import load_pdf
from app.services.llm_service import extract_invoice_data
from app.services.email_service import send_notification
from app.db.database import save_invoice, SessionLocal
from app.db.models import Invoice

logger = logging.getLogger(__name__)


def parse_email_attachment(state: InvoiceState) -> InvoiceState:
    """Node: Parse email attachment and load PDF content."""
    try:
        logger.info(f"Parsing attachment: {state.attachment_path}")
        state.current_step = "pdf_parsing"
        
        if state.attachment_bytes:
            pdf_text = load_pdf(state.attachment_bytes)
            state.pdf_text = pdf_text
        else:
            logger.warning("No attachment bytes provided")
            state.error_message = "No attachment data found"
            state.needs_review = True
            return state
            
        logger.info("Attachment parsed successfully")
        return state
        
    except Exception as e:
        logger.error(f"Error parsing attachment: {str(e)}")
        state.error_message = f"Failed to parse PDF: {str(e)}"
        state.needs_review = True
        return state


def extract_invoice_fields(state: InvoiceState) -> InvoiceState:
    """Node: Use LLM to extract invoice fields from PDF text."""
    try:
        if not state.pdf_text:
            state.error_message = "No PDF text available for extraction"
            state.needs_review = True
            return state
            
        logger.info("Extracting invoice fields using LLM")
        state.current_step = "llm_extraction"
        
        extracted = extract_invoice_data(state.pdf_text)
        state.extracted_data = extracted
        
        # Map extracted data to state fields
        state.vendor = extracted.get("vendor", "")
        state.invoice_number = extracted.get("invoice_number", "")
        state.total_amount = extracted.get("total_amount", 0.0)
        state.invoice_date = extracted.get("invoice_date", "")
        state.due_date = extracted.get("due_date", "")
        state.items = extracted.get("items", [])
        
        logger.info(f"Extracted invoice: {state.invoice_number} from {state.vendor}")
        return state
        
    except Exception as e:
        logger.error(f"Error extracting invoice data: {str(e)}")
        state.error_message = f"LLM extraction failed: {str(e)}"
        state.needs_review = True
        return state


def validate_invoice(state: InvoiceState) -> InvoiceState:
    """Node: Validate extracted invoice data."""
    try:
        logger.info("Validating invoice data")
        state.current_step = "validation"
        state.validation_errors = []
        
        # Validation rules
        if not state.vendor or state.vendor.strip() == "":
            state.validation_errors.append("Vendor name is missing")
            
        if not state.invoice_number or state.invoice_number.strip() == "":
            state.validation_errors.append("Invoice number is missing")
            
        if state.total_amount <= 0:
            state.validation_errors.append("Total amount must be greater than 0")
            
        if not state.invoice_date or state.invoice_date.strip() == "":
            state.validation_errors.append("Invoice date is missing")
        
        # Check for suspicious patterns
        if state.total_amount > 1000000:  # Unusually high amount
            state.is_suspicious = True
            state.review_reason = "Unusually high invoice amount"
            
        if len(state.items) == 0 and state.total_amount > 0:
            state.is_suspicious = True
            state.review_reason = "No line items found but total amount present"
        
        state.is_valid = len(state.validation_errors) == 0
        
        if state.is_valid:
            logger.info("Invoice validation passed")
        else:
            logger.warning(f"Validation errors: {state.validation_errors}")
            state.needs_review = True
            
        return state
        
    except Exception as e:
        logger.error(f"Error validating invoice: {str(e)}")
        state.error_message = f"Validation failed: {str(e)}"
        state.needs_review = True
        return state


def save_to_database(state: InvoiceState) -> InvoiceState:
    """Node: Save validated invoice to database."""
    try:
        if not state.is_valid:
            logger.warning("Skipping save due to validation errors")
            return state
            
        logger.info("Saving invoice to database")
        state.current_step = "database_save"
        
        db = SessionLocal()
        invoice = Invoice(
            vendor=state.vendor,
            total=state.total_amount,
            raw=str(state.extracted_data)
        )
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        state.record_id = invoice.id
        state.saved = True
        
        db.close()
        
        logger.info(f"Invoice saved with ID: {state.record_id}")
        return state
        
    except Exception as e:
        logger.error(f"Error saving invoice: {str(e)}")
        state.error_message = f"Failed to save: {str(e)}"
        state.needs_review = True
        db.close()
        return state


def send_success_notification(state: InvoiceState) -> InvoiceState:
    """Node: Send success email notification."""
    try:
        if not state.saved:
            logger.warning("Not sending notification - invoice not saved")
            return state
            
        logger.info(f"Sending success notification to {state.email_from}")
        state.current_step = "notification"
        
        message = f"""
Invoice Processing Complete

Invoice ID: {state.record_id}
Vendor: {state.vendor}
Invoice #: {state.invoice_number}
Amount: ${state.total_amount:.2f}
Date: {state.invoice_date}

Your invoice has been successfully processed and stored in our system.
"""
        
        send_notification(
            to=state.email_from,
            subject="Invoice Processing Complete",
            body=message,
            html_body=f"<h2>Invoice Processing Complete</h2><p>{message}</p>"
        )
        
        return state
        
    except Exception as e:
        logger.error(f"Error sending notification: {str(e)}")
        return state


def send_review_request(state: InvoiceState) -> InvoiceState:
    """Node: Send email requesting human review."""
    try:
        if not state.needs_review:
            return state
            
        logger.info("Sending review request notification")
        state.current_step = "review_request"
        
        review_details = f"""
Invoice Requires Review

Vendor: {state.vendor}
Invoice #: {state.invoice_number}
Amount: ${state.total_amount:.2f}
Review Reason: {state.review_reason or 'Validation failed'}

Validation Errors:
{chr(10).join(f'- {err}' for err in state.validation_errors) if state.validation_errors else 'None'}

Error Message: {state.error_message or 'None'}
"""
        
        send_notification(
            to="review@example.com",
            subject=f"Invoice Review Required: {state.invoice_number}",
            body=review_details,
            html_body=f"<pre>{review_details}</pre>"
        )
        
        return state
        
    except Exception as e:
        logger.error(f"Error sending review request: {str(e)}")
        return state