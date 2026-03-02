# app/db/models.py
from sqlalchemy import Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()


class Invoice(Base):
    """Invoice model for storing processed invoices."""
    
    __tablename__ = "invoices"

    # Primary key
    id = Column(Integer, primary_key=True, index=True)
    
    # Invoice details
    vendor = Column(String, index=True, nullable=False)
    invoice_number = Column(String, index=True, nullable=True)
    total = Column(Float, nullable=False)
    
    # Metadata
    raw = Column(Text, nullable=True)  # Store full extracted data as JSON string
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    def __repr__(self):
        return f"<Invoice(id={self.id}, vendor='{self.vendor}', total={self.total})>"