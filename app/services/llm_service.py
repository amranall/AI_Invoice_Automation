# app/services/llm_service.py
import json
import logging
import re
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


def extract_invoice_data(pdf_text: str) -> Dict[str, Any]:
    """
    Extract structured invoice data from PDF text using pattern matching and heuristics.
    
    This is a placeholder implementation using regex patterns. In production,
    you would integrate with an LLM service like OpenAI, Anthropic, or local models.
    
    Args:
        pdf_text: Extracted text from invoice PDF
        
    Returns:
        dict: Extracted invoice data with keys:
            - vendor: Vendor/company name
            - invoice_number: Invoice number
            - total_amount: Total invoice amount
            - invoice_date: Invoice date
            - due_date: Due date
            - items: List of line items
    """
    try:
        logger.info("Extracting invoice data from PDF text")
        
        if not pdf_text:
            raise ValueError("Empty PDF text provided")
        
        # Initialize result dictionary
        result = {
            "vendor": "",
            "invoice_number": "",
            "total_amount": 0.0,
            "invoice_date": "",
            "due_date": "",
            "items": [],
            "raw_text": pdf_text[:500]  # Store first 500 chars for reference
        }
        
        # Extract vendor name - often at the top of document
        vendor_patterns = [
            r"(?:From|Vendor|Company):\s*([^\n]+)",
            r"^([A-Z][A-Za-z\s&.,-]+)\s*\n",
        ]
        for pattern in vendor_patterns:
            match = re.search(pattern, pdf_text, re.IGNORECASE)
            if match:
                result["vendor"] = match.group(1).strip()
                break
        
        # Extract invoice number
        invoice_patterns = [
            r"(?:Invoice|Invoice #|INV|IN)[\s#:]*([A-Z0-9-]+)",
            r"(?:Invoice No\.?|#)[\s:]*([A-Z0-9-]+)",
        ]
        for pattern in invoice_patterns:
            match = re.search(pattern, pdf_text, re.IGNORECASE)
            if match:
                result["invoice_number"] = match.group(1).strip()
                break
        
        # Extract invoice date
        date_patterns = [
            r"(?:Invoice Date|Date|Issued)[\s:]*([A-Za-z0-9\s/,-]+?)(?:\n|$)",
            r"(\d{1,2}[-/]\d{1,2}[-/]\d{2,4})",
        ]
        for pattern in date_patterns:
            match = re.search(pattern, pdf_text, re.IGNORECASE)
            if match:
                result["invoice_date"] = match.group(1).strip()
                break
        
        # Extract due date
        due_patterns = [
            r"(?:Due Date|Due|Payment Due)[\s:]*([A-Za-z0-9\s/,-]+?)(?:\n|$)",
            r"(?:Payment Due|Terms)[\s:]*([A-Za-z0-9\s/,-]+?)(?:\n|$)",
        ]
        for pattern in due_patterns:
            match = re.search(pattern, pdf_text, re.IGNORECASE)
            if match:
                result["due_date"] = match.group(1).strip()
                break
        
        # Extract total amount
        amount_patterns = [
            r"(?:Total|Grand Total|Amount Due|Total Due)[\s:$]*([0-9,]+\.?[0-9]*)",
            r"Total.*?([0-9,]+\.[0-9]{2})",
            r"\$\s*([0-9,]+\.?[0-9]*)",
        ]
        
        amounts = []
        for pattern in amount_patterns:
            matches = re.findall(pattern, pdf_text, re.IGNORECASE)
            for match in matches:
                try:
                    amount = float(match.replace(",", ""))
                    if amount > 0:
                        amounts.append(amount)
                except ValueError:
                    continue
        
        # Use the largest amount found as the total
        if amounts:
            result["total_amount"] = max(amounts)
        
        # Extract line items (description and amount pairs)
        # Look for patterns like "Description ... amount"
        item_pattern = r"([A-Za-z0-9\s\-\.(),]+?)\s+\$?\s*([0-9,]+\.?[0-9]*)"
        item_matches = re.findall(item_pattern, pdf_text)
        
        items = []
        for description, amount in item_matches:
            description = description.strip()
            try:
                amount_float = float(amount.replace(",", ""))
                if len(description) > 3 and amount_float > 0:  # Filter out noise
                    items.append({
                        "description": description,
                        "amount": amount_float
                    })
            except ValueError:
                continue
        
        # Remove duplicate items and keep unique ones
        unique_items = []
        seen = set()
        for item in items:
            key = (item["description"].lower(), item["amount"])
            if key not in seen:
                unique_items.append(item)
                seen.add(key)
        
        result["items"] = unique_items[:20]  # Limit to 20 items
        
        # Validation
        if not result["vendor"]:
            result["vendor"] = "Unknown Vendor"
        if not result["invoice_number"]:
            result["invoice_number"] = f"INV-{datetime.now().timestamp()}"
        
        logger.info(f"Successfully extracted invoice data: {result['invoice_number']} from {result['vendor']}")
        logger.debug(f"Extracted data: {json.dumps(result, default=str)}")
        
        return result
        
    except Exception as e:
        logger.error(f"Error extracting invoice data: {str(e)}")
        raise


def validate_extracted_data(data: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate extracted invoice data.
    
    Args:
        data: Extracted invoice data dictionary
        
    Returns:
        tuple: (is_valid: bool, errors: list[str])
    """
    errors = []
    
    if not data.get("vendor"):
        errors.append("Vendor name is required")
    
    if not data.get("invoice_number"):
        errors.append("Invoice number is required")
    
    if not isinstance(data.get("total_amount"), (int, float)) or data.get("total_amount", 0) <= 0:
        errors.append("Valid total amount is required")
    
    if not data.get("invoice_date"):
        errors.append("Invoice date is required")
    
    return len(errors) == 0, errors


def enrich_invoice_data(data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Enrich extracted data with additional processing.
    
    Args:
        data: Extracted invoice data
        
    Returns:
        dict: Enriched data with additional fields
    """
    enriched = data.copy()
    
    # Add processing timestamp
    enriched["processed_at"] = datetime.now().isoformat()
    
    # Calculate item total from line items
    if enriched.get("items"):
        item_total = sum(item.get("amount", 0) for item in enriched["items"])
        enriched["items_total"] = item_total
    
    # Normalize vendor name
    if enriched.get("vendor"):
        enriched["vendor_normalized"] = enriched["vendor"].upper().strip()
    
    return enriched