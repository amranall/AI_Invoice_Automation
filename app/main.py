# app/main.py
import logging
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse
import io

from app.graph.workflow import invoice_workflow
from app.graph.state import InvoiceState
from app.config import settings
from app.db.database import init_db, get_invoices, get_invoice

# Configure logging
logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered invoice automation and processing system"
)

# Initialize database on startup
@app.on_event("startup")
async def startup_event():
    """Initialize database on application startup."""
    try:
        init_db()
        logger.info("Application started successfully")
    except Exception as e:
        logger.error(f"Error during startup: {str(e)}")


@app.post("/webhook/email")
async def handle_email(
    email_from: str,
    email_subject: str,
    attachment: UploadFile = File(...)
) -> JSONResponse:
    """
    Webhook endpoint to receive and process invoice emails.
    
    Args:
        email_from: Sender's email address
        email_subject: Email subject line
        attachment: PDF file attachment
        
    Returns:
        JSON response with processing result
    """
    try:
        logger.info(f"Received email from {email_from} with attachment {attachment.filename}")
        
        # Read attachment bytes
        attachment_bytes = await attachment.read()
        
        if not attachment_bytes:
            raise HTTPException(status_code=400, detail="No attachment data")
        
        # Create initial state
        initial_state = InvoiceState(
            email_from=email_from,
            email_subject=email_subject,
            attachment_path=attachment.filename or "unknown.pdf",
            attachment_bytes=attachment_bytes,
            current_step="initial"
        )
        
        logger.info(f"Processing invoice from {email_from}")
        
        # Run workflow
        result_dict = await invoice_workflow.ainvoke(initial_state.model_dump())
        
        # Convert result dict back to InvoiceState
        result_state = InvoiceState(**result_dict)
        
        # Prepare response
        response = {
            "status": "success" if result_state.saved else "needs_review",
            "record_id": result_state.record_id,
            "vendor": result_state.vendor,
            "invoice_number": result_state.invoice_number,
            "total_amount": result_state.total_amount,
            "is_valid": result_state.is_valid,
            "needs_review": result_state.needs_review,
            "review_reason": result_state.review_reason,
            "error_message": result_state.error_message
        }
        
        logger.info(f"Invoice processing completed: {response}")
        return JSONResponse(content=response, status_code=200)
        
    except Exception as e:
        logger.error(f"Error processing email: {str(e)}")
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.post("/upload-invoice")
async def upload_invoice(
    email_from: str = "manual@example.com",
    file: UploadFile = File(...)
) -> JSONResponse:
    """
    Direct invoice upload endpoint for manual processing.
    
    Args:
        email_from: Email address for notifications
        file: PDF file to process
        
    Returns:
        JSON response with processing result
    """
    try:
        logger.info(f"Received direct upload: {file.filename}")
        
        attachment_bytes = await file.read()
        
        if not attachment_bytes:
            raise HTTPException(status_code=400, detail="No file data")
        
        initial_state = InvoiceState(
            email_from=email_from,
            email_subject="Manual Invoice Upload",
            attachment_path=file.filename or "unknown.pdf",
            attachment_bytes=attachment_bytes,
            current_step="initial"
        )
        
        # Run workflow
        result_dict = await invoice_workflow.ainvoke(initial_state.model_dump())
        
        # Convert result dict back to InvoiceState
        result_state = InvoiceState(**result_dict)
        
        response = {
            "status": "success" if result_state.saved else "needs_review",
            "record_id": result_state.record_id,
            "vendor": result_state.vendor,
            "invoice_number": result_state.invoice_number,
            "total_amount": result_state.total_amount,
            "is_valid": result_state.is_valid,
            "items_count": len(result_state.items)
        }
        
        return JSONResponse(content=response, status_code=200)
        
    except Exception as e:
        logger.error(f"Error uploading invoice: {str(e)}")
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.get("/invoices")
async def list_invoices(vendor: str = None, limit: int = 100) -> JSONResponse:
    """
    List processed invoices.
    
    Args:
        vendor: Optional vendor filter
        limit: Maximum number of results
        
    Returns:
        List of invoices
    """
    try:
        invoices = get_invoices(vendor=vendor, limit=limit)
        
        result = [
            {
                "id": inv.id,
                "vendor": inv.vendor,
                "total": inv.total,
            }
            for inv in invoices
        ]
        
        return JSONResponse(content=result)
        
    except Exception as e:
        logger.error(f"Error listing invoices: {str(e)}")
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.get("/invoices/{invoice_id}")
async def get_invoice_detail(invoice_id: int) -> JSONResponse:
    """
    Get invoice details by ID.
    
    Args:
        invoice_id: Invoice ID
        
    Returns:
        Invoice details
    """
    try:
        invoice = get_invoice(invoice_id)
        
        if not invoice:
            raise HTTPException(status_code=404, detail="Invoice not found")
        
        return JSONResponse(content={
            "id": invoice.id,
            "vendor": invoice.vendor,
            "total": invoice.total,
            "raw": invoice.raw
        })
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error retrieving invoice: {str(e)}")
        return JSONResponse(
            content={"status": "error", "message": str(e)},
            status_code=500
        )


@app.get("/health")
async def health_check() -> JSONResponse:
    """Health check endpoint."""
    return JSONResponse(content={"status": "healthy", "app": settings.app_name})


@app.get("/")
async def root():
    """Root endpoint with API documentation."""
    return {
        "app": settings.app_name,
        "version": settings.app_version,
        "endpoints": {
            "POST": {
                "/webhook/email": "Process invoice from email webhook",
                "/upload-invoice": "Upload invoice file directly"
            },
            "GET": {
                "/invoices": "List processed invoices",
                "/invoices/{id}": "Get invoice details",
                "/health": "Health check"
            }
        }
    }


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000,
        log_level=settings.log_level.lower()
    )