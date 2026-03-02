# app/db/database.py
import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from typing import Optional, List

from app.config import settings
from app.db.models import Base, Invoice

logger = logging.getLogger(__name__)

# Create database engine
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
)

# Create session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db():
    """Initialize database - create all tables."""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Error initializing database: {str(e)}")
        raise


def get_db() -> Session:
    """Get database session."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def save_invoice(data: dict) -> int:
    """
    Save invoice to database.
    
    Args:
        data: Invoice data dictionary with keys: vendor, total, raw
        
    Returns:
        int: Invoice ID
        
    Raises:
        Exception: If save fails
    """
    try:
        db = SessionLocal()
        
        invoice = Invoice(
            vendor=data.get("vendor", "Unknown"),
            total=data.get("total_amount", data.get("total", 0.0)),
            raw=str(data)
        )
        
        db.add(invoice)
        db.commit()
        db.refresh(invoice)
        
        invoice_id = invoice.id
        db.close()
        
        logger.info(f"Invoice saved with ID: {invoice_id}")
        return invoice_id
        
    except Exception as e:
        logger.error(f"Error saving invoice: {str(e)}")
        db.close()
        raise


def get_invoice(invoice_id: int) -> Optional[Invoice]:
    """
    Retrieve invoice by ID.
    
    Args:
        invoice_id: Invoice ID
        
    Returns:
        Invoice object or None if not found
    """
    try:
        db = SessionLocal()
        invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
        db.close()
        return invoice
    except Exception as e:
        logger.error(f"Error retrieving invoice: {str(e)}")
        return None


def get_invoices(vendor: Optional[str] = None, limit: int = 100) -> List[Invoice]:
    """
    Retrieve invoices, optionally filtered by vendor.
    
    Args:
        vendor: Optional vendor name to filter by
        limit: Maximum number of invoices to return
        
    Returns:
        List of Invoice objects
    """
    try:
        db = SessionLocal()
        query = db.query(Invoice)
        
        if vendor:
            query = query.filter(Invoice.vendor.ilike(f"%{vendor}%"))
        
        invoices = query.order_by(Invoice.id.desc()).limit(limit).all()
        db.close()
        return invoices
    except Exception as e:
        logger.error(f"Error retrieving invoices: {str(e)}")
        return []


def delete_invoice(invoice_id: int) -> bool:
    """
    Delete invoice by ID.
    
    Args:
        invoice_id: Invoice ID
        
    Returns:
        bool: True if deleted, False otherwise
    """
    try:
        db = SessionLocal()
        invoice = db.query(Invoice).filter(Invoice.id == invoice_id).first()
        
        if invoice:
            db.delete(invoice)
            db.commit()
            db.close()
            logger.info(f"Invoice {invoice_id} deleted")
            return True
        
        db.close()
        return False
        
    except Exception as e:
        logger.error(f"Error deleting invoice: {str(e)}")
        return False