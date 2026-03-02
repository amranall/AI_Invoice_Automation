# app/graph/state.py
from typing import Any, Optional
from pydantic import BaseModel, Field


class InvoiceState(BaseModel):
    """Unified state for the invoice processing workflow."""
    
    # Input data
    email_from: str = ""
    email_subject: str = ""
    attachment_path: str = ""
    attachment_bytes: Optional[bytes] = None
    
    # Processing stages
    pdf_text: str = ""
    extracted_data: dict = Field(default_factory=dict)
    validation_errors: list = Field(default_factory=list)
    is_valid: bool = False
    is_suspicious: bool = False
    
    # Output data
    vendor: str = ""
    invoice_number: str = ""
    total_amount: float = 0.0
    invoice_date: str = ""
    due_date: str = ""
    items: list = Field(default_factory=list)
    
    # Database storage
    record_id: Optional[int] = None
    saved: bool = False
    
    # Human review
    needs_review: bool = False
    review_reason: str = ""
    
    # Processing metadata
    current_step: str = "initial"
    error_message: str = ""
    
    class Config:
        arbitrary_types_allowed = True