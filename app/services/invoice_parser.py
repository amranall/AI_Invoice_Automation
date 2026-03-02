# app/services/invoice_parser.py
import pdfplumber
import logging
from typing import Optional
from io import BytesIO

logger = logging.getLogger(__name__)


def load_pdf(pdf_bytes: bytes) -> str:
    """
    Load PDF and extract text content.
    
    Args:
        pdf_bytes: Raw PDF file bytes
        
    Returns:
        str: Extracted text from all pages
        
    Raises:
        Exception: If PDF cannot be parsed
    """
    try:
        if not pdf_bytes:
            raise ValueError("Empty PDF bytes provided")
        
        logger.info(f"Loading PDF ({len(pdf_bytes)} bytes)")
        
        pdf_file = BytesIO(pdf_bytes)
        all_text = []
        
        with pdfplumber.open(pdf_file) as pdf:
            if not pdf.pages:
                raise ValueError("PDF has no pages")
            
            logger.info(f"PDF has {len(pdf.pages)} pages")
            
            # Extract text from all pages
            for page_num, page in enumerate(pdf.pages, 1):
                try:
                    text = page.extract_text()
                    if text:
                        all_text.append(f"--- Page {page_num} ---\n{text}")
                    
                    # Also try to extract tables if present
                    tables = page.extract_tables()
                    if tables:
                        for table in tables:
                            table_text = "\n".join([
                                "\t".join(str(cell) if cell else "" for cell in row)
                                for row in table
                            ])
                            all_text.append(f"--- Table on Page {page_num} ---\n{table_text}")
                            
                except Exception as e:
                    logger.warning(f"Error extracting from page {page_num}: {str(e)}")
                    continue
        
        extracted_text = "\n\n".join(all_text)
        
        if not extracted_text.strip():
            raise ValueError("No text could be extracted from PDF")
        
        logger.info(f"Successfully extracted {len(extracted_text)} characters from PDF")
        return extracted_text
        
    except Exception as e:
        logger.error(f"Error loading PDF: {str(e)}")
        raise


def extract_pdf_metadata(pdf_bytes: bytes) -> dict:
    """
    Extract metadata from PDF.
    
    Args:
        pdf_bytes: Raw PDF file bytes
        
    Returns:
        dict: PDF metadata (title, author, etc.)
    """
    try:
        pdf_file = BytesIO(pdf_bytes)
        metadata = {}
        
        with pdfplumber.open(pdf_file) as pdf:
            if pdf.metadata:
                metadata = {
                    "title": pdf.metadata.get("Title", ""),
                    "author": pdf.metadata.get("Author", ""),
                    "subject": pdf.metadata.get("Subject", ""),
                    "creator": pdf.metadata.get("Creator", ""),
                    "pages": len(pdf.pages)
                }
        
        logger.info(f"Extracted PDF metadata: {metadata}")
        return metadata
        
    except Exception as e:
        logger.error(f"Error extracting PDF metadata: {str(e)}")
        return {"error": str(e)}


def get_pdf_page_count(pdf_bytes: bytes) -> int:
    """
    Get the number of pages in a PDF.
    
    Args:
        pdf_bytes: Raw PDF file bytes
        
    Returns:
        int: Number of pages
    """
    try:
        pdf_file = BytesIO(pdf_bytes)
        
        with pdfplumber.open(pdf_file) as pdf:
            return len(pdf.pages)
            
    except Exception as e:
        logger.error(f"Error getting page count: {str(e)}")
        return 0