#!/usr/bin/env python
"""
Example client script to test the Invoice Automation API.

Usage:
    python client_example.py
"""

import requests
import json
from pathlib import Path


API_BASE_URL = "http://localhost:8000"


def test_health_check():
    """Test the health check endpoint."""
    print("\n📋 Testing Health Check...")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_api_info():
    """Get API information."""
    print("\n📋 Getting API Information...")
    response = requests.get(f"{API_BASE_URL}/")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_list_invoices():
    """List all invoices."""
    print("\n📋 Listing Invoices...")
    response = requests.get(f"{API_BASE_URL}/invoices", params={"limit": 10})
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")


def test_get_invoice(invoice_id=1):
    """Get a specific invoice."""
    print(f"\n📋 Getting Invoice {invoice_id}...")
    response = requests.get(f"{API_BASE_URL}/invoices/{invoice_id}")
    print(f"Status: {response.status_code}")
    if response.status_code == 200:
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    else:
        print(f"Error: {response.json()}")


def create_sample_pdf():
    """Create a sample PDF invoice for testing using reportlab."""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from io import BytesIO
    
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    
    # Title
    c.setFont("Helvetica-Bold", 20)
    c.drawString(50, 750, "SAMPLE INVOICE")
    
    # Company info
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, 720, "Sample Corporation")
    c.setFont("Helvetica", 10)
    c.drawString(50, 705, "123 Business Avenue")
    c.drawString(50, 695, "New York, NY 10001")
    c.drawString(50, 685, "Phone: (555) 123-4567")
    
    # Invoice details section
    c.setFont("Helvetica", 11)
    y = 650
    
    details = [
        ("Invoice #:", "INV-2024-001234"),
        ("Invoice Date:", "January 15, 2024"),
        ("Due Date:", "February 15, 2024"),
        ("Bill To:", "Customer Corporation"),
    ]
    
    for label, value in details:
        c.setFont("Helvetica-Bold", 11)
        c.drawString(50, y, label)
        c.setFont("Helvetica", 11)
        c.drawString(180, y, value)
        y -= 18
    
    # Items section
    y -= 15
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Items and Services:")
    
    # Table header
    y -= 25
    c.setFont("Helvetica-Bold", 10)
    c.drawString(50, y, "Description")
    c.drawString(300, y, "Qty")
    c.drawString(350, y, "Unit Price")
    c.drawString(430, y, "Amount")
    
    # Table line
    y -= 5
    c.line(50, y, 550, y)
    
    # Table rows
    y -= 20
    c.setFont("Helvetica", 10)
    items = [
        ("Professional Consulting Services", "10", "$100.00", "$1,000.00"),
        ("Software License - Annual", "1", "$2,500.00", "$2,500.00"),
        ("Technical Support & Maintenance", "1", "$1,500.00", "$1,500.00"),
    ]
    
    for desc, qty, price, amount in items:
        c.drawString(50, y, desc)
        c.drawString(310, y, qty)
        c.drawString(360, y, price)
        c.drawString(450, y, amount)
        y -= 18
    
    # Totals section
    y -= 15
    c.line(50, y, 550, y)
    y -= 20
    
    c.setFont("Helvetica", 10)
    c.drawString(380, y, "Subtotal:")
    c.drawString(475, y, "$5,000.00")
    
    y -= 18
    c.drawString(380, y, "Tax (10%):")
    c.drawString(475, y, "$500.00")
    
    y -= 20
    c.setFont("Helvetica-Bold", 12)
    c.drawString(380, y, "Total Due:")
    c.drawString(475, y, "$5,500.00")
    
    # Footer
    y -= 60
    c.setFont("Helvetica", 9)
    c.drawString(50, y, "Thank you for your business!")
    c.drawString(50, y - 15, "Payment terms: Net 30 days")
    
    c.save()
    buffer.seek(0)
    return buffer


def test_upload_invoice():
    """Upload an invoice for processing."""
    print("\n📤 Testing Invoice Upload...")
    
    try:
        # Create a sample PDF
        print("   ⏳ Creating sample PDF invoice...")
        pdf_file = create_sample_pdf()
        files = {"file": ("sample_invoice.pdf", pdf_file, "application/pdf")}
        
        data = {"email_from": "test@example.com"}
        
        print("   ⏳ Uploading to API...")
        response = requests.post(
            f"{API_BASE_URL}/upload-invoice",
            files=files,
            data=data
        )
        
        print(f"\n   Status Code: {response.status_code}")
        result = response.json()
        
        if response.status_code == 200:
            print(f"\n   ✅ Invoice uploaded and processed successfully!")
            print(f"   {'─' * 50}")
            print(f"   📊 Record ID:        {result.get('record_id')}")
            print(f"   🏢 Vendor:          {result.get('vendor')}")
            print(f"   📄 Invoice #:       {result.get('invoice_number')}")
            print(f"   💰 Total Amount:    ${result.get('total_amount', 0):.2f}")
            print(f"   ✔️  Is Valid:        {result.get('is_valid')}")
            print(f"   📌 Status:          {'Saved' if result.get('status') == 'success' else result.get('status')}")
            print(f"   {'─' * 50}")
        else:
            print(f"\n   ❌ Upload failed!")
            print(f"   Response: {json.dumps(result, indent=2)}")
        
    except Exception as e:
        print(f"\n   ❌ Error: {str(e)}")
        print("   Make sure the API server is running:")
        print("   uv run uvicorn app.main:app --port 8000")


def main():
    """Run all tests."""
    print("=" * 60)
    print("AI Invoice Automation - API Test Client")
    print("=" * 60)
    
    try:
        # Test basic connectivity
        print("\n🔌 Testing API connectivity...")
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        print(f"✓ API is accessible")
    except requests.exceptions.ConnectionError:
        print(f"✗ Cannot connect to API at {API_BASE_URL}")
        print(f"  Make sure the server is running:")
        print(f"  python -m app.main")
        return
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return
    
    # Run tests
    test_health_check()
    test_api_info()
    test_list_invoices()
    test_upload_invoice()
    
    print("\n" + "=" * 60)
    print("✅ Testing completed!")
    print("=" * 60)
    print("\n📖 For detailed API documentation, visit:")
    print(f"   {API_BASE_URL}/docs  (Swagger UI)")
    print(f"   {API_BASE_URL}/redoc (ReDoc)")


if __name__ == "__main__":
    import sys
    
    # Handle command line arguments
    if "--help" in sys.argv:
        print("Usage: python client_example.py")
        print("\nOptions:")
        print("  --help        Show this help message")
        sys.exit(0)
    
    main()
