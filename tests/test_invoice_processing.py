# tests/test_invoice_processing.py
"""Test invoice processing workflow"""

import pytest
from app.graph.state import InvoiceState
from app.services.llm_service import extract_invoice_data, validate_extracted_data
from app.services.invoice_parser import load_pdf
from io import BytesIO


# Sample PDF text for testing
SAMPLE_INVOICE_TEXT = """
ACME CORPORATION
123 Business Ave, New York, NY 10001

INVOICE

Invoice Number: INV-2024-001
Date: January 15, 2024
Due Date: February 15, 2024

Bill To:
Customer Corp
456 Commerce St
Boston, MA 02101

Items and Services:
Description                          Quantity    Rate        Amount
Professional Services                  10      $100.00    $1,000.00
Software License                        1    $2,500.00    $2,500.00
Support and Maintenance                 1    $1,500.00    $1,500.00

Subtotal:                                                  $5,000.00
Tax (10%):                                                  $500.00
Total Due:                                               $5,500.00

Thank you for your business!
"""


def test_extract_invoice_data():
    """Test invoice data extraction from text."""
    result = extract_invoice_data(SAMPLE_INVOICE_TEXT)
    
    assert result["vendor"] == "ACME CORPORATION"
    assert result["invoice_number"] == "INV-2024-001"
    assert result["total_amount"] == 5500.0
    assert "2024" in result["invoice_date"]
    assert "2024" in result["due_date"]


def test_validate_extracted_data():
    """Test validation of extracted invoice data."""
    valid_data = {
        "vendor": "ACME Corp",
        "invoice_number": "INV-001",
        "total_amount": 1000.0,
        "invoice_date": "2024-01-15"
    }
    
    is_valid, errors = validate_extracted_data(valid_data)
    assert is_valid
    assert len(errors) == 0


def test_validate_missing_vendor():
    """Test validation with missing vendor."""
    invalid_data = {
        "vendor": "",
        "invoice_number": "INV-001",
        "total_amount": 1000.0,
        "invoice_date": "2024-01-15"
    }
    
    is_valid, errors = validate_extracted_data(invalid_data)
    assert not is_valid
    assert "Vendor" in errors[0]


def test_validate_zero_amount():
    """Test validation with zero amount."""
    invalid_data = {
        "vendor": "ACME",
        "invoice_number": "INV-001",
        "total_amount": 0.0,
        "invoice_date": "2024-01-15"
    }
    
    is_valid, errors = validate_extracted_data(invalid_data)
    assert not is_valid


def test_invoice_state_initialization():
    """Test InvoiceState initialization."""
    state = InvoiceState(
        email_from="test@example.com",
        email_subject="Invoice",
        attachment_path="test.pdf"
    )
    
    assert state.email_from == "test@example.com"
    assert state.is_valid is False
    assert state.record_id is None
    assert state.saved is False


def test_invoice_state_with_data():
    """Test InvoiceState with extracted data."""
    state = InvoiceState(
        email_from="test@example.com",
        email_subject="Invoice",
        attachment_path="test.pdf",
        vendor="ACME Corp",
        invoice_number="INV-001",
        total_amount=1234.56,
        is_valid=True
    )
    
    assert state.vendor == "ACME Corp"
    assert state.invoice_number == "INV-001"
    assert state.total_amount == 1234.56
    assert state.is_valid is True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
