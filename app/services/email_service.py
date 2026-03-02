# app/services/email_service.py
import smtplib
import logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)


def send_notification(
    to: str,
    subject: str,
    body: str,
    html_body: Optional[str] = None,
    from_email: Optional[str] = None
) -> bool:
    """
    Send email notification via SMTP.
    
    Args:
        to: Recipient email address
        subject: Email subject
        body: Plain text email body
        html_body: Optional HTML email body
        from_email: Sender email address (defaults to config value)
    
    Returns:
        bool: True if email sent successfully, False otherwise
    """
    try:
        logger.info(f"Sending email to {to} with subject: {subject}")
        
        if not to or "@" not in to:
            logger.error(f"Invalid email address: {to}")
            return False
        
        from_email = from_email or settings.email_from
        
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = from_email
        msg["To"] = to
        
        # Attach plain text version
        text_part = MIMEText(body, "plain")
        msg.attach(text_part)
        
        # Attach HTML version if provided
        if html_body:
            html_part = MIMEText(html_body, "html")
            msg.attach(html_part)
        
        # Send email via SMTP
        with smtplib.SMTP(settings.email_smtp_host, settings.email_smtp_port) as server:
            if settings.email_use_tls:
                server.starttls()
            
            if settings.email_smtp_user and settings.email_smtp_password:
                server.login(settings.email_smtp_user, settings.email_smtp_password)
            
            server.send_message(msg)
        
        logger.info(f"Email sent successfully to {to}")
        return True
        
    except smtplib.SMTPException as e:
        logger.error(f"SMTP error sending email: {str(e)}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error sending email: {str(e)}")
        return False


def send_invoice_received_confirmation(email: str, invoice_number: str) -> bool:
    """Send confirmation that invoice was received."""
    subject = f"Invoice {invoice_number} - Processing Started"
    body = f"""
Hello,

We have received your invoice {invoice_number} and it is now being processed.

You will receive another email once processing is complete.

Thank you!
Invoice Automation System
"""
    html_body = f"""
<html>
    <body>
        <h2>Invoice {invoice_number} - Processing Started</h2>
        <p>Hello,</p>
        <p>We have received your invoice <strong>{invoice_number}</strong> and it is now being processed.</p>
        <p>You will receive another email once processing is complete.</p>
        <p>Thank you!<br/>Invoice Automation System</p>
    </body>
</html>
"""
    return send_notification(email, subject, body, html_body)


def send_invoice_processing_error(email: str, error_message: str) -> bool:
    """Send error notification to sender."""
    subject = "Invoice Processing Error"
    body = f"""
Hello,

An error occurred while processing your invoice:

{error_message}

Please check your invoice and try again, or contact support for assistance.

Thank you!
Invoice Automation System
"""
    html_body = f"""
<html>
    <body>
        <h2>Invoice Processing Error</h2>
        <p>Hello,</p>
        <p>An error occurred while processing your invoice:</p>
        <pre>{error_message}</pre>
        <p>Please check your invoice and try again, or contact support for assistance.</p>
        <p>Thank you!<br/>Invoice Automation System</p>
    </body>
</html>
"""
    return send_notification(email, subject, body, html_body)