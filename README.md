# AI Invoice Automation

An intelligent invoice processing system that uses LangGraph and LLMs to automatically extract, validate, and store invoice data from PDF attachments.

## Features

- **Email Integration**: Receive and process invoices via email webhooks
- **PDF Extraction**: Automatically extract text and structured data from PDF invoices
- **LLM-Powered Data Extraction**: Use AI to intelligently extract invoice fields (vendor, amount, date, items, etc.)
- **Validation**: Validate extracted data quality and flag suspicious invoices
- **Database Storage**: SQLAlchemy-based storage for processed invoices
- **Email Notifications**: Send processing status and review requests via email
- **LangGraph Workflow**: Orchestrated multi-step processing with conditional routing
- **REST API**: FastAPI endpoints for webhook integration and direct uploads

## Architecture

```
Email/File Input
    ↓
Parse PDF (pdfplumber)
    ↓
Extract Fields (LLM-powered)
    ↓
Validate Data
    ↓
├─→ Valid → Save to Database → Send Success Email → END
└─→ Invalid/Suspicious → Queue for Human Review → Send Review Email → END
```

## Project Structure

```
ai_invoice_automation/
├── app/
│   ├── config.py              # Configuration management
│   ├── main.py                # FastAPI application
│   ├── __init__.py
│   ├── db/
│   │   ├── database.py        # Database operations
│   │   ├── models.py          # SQLAlchemy models
│   │   └── __init__.py
│   ├── graph/
│   │   ├── state.py           # LangGraph state definition
│   │   ├── nodes.py           # Workflow nodes/steps
│   │   ├── workflow.py        # LangGraph workflow setup
│   │   └── __init__.py
│   └── services/
│       ├── email_service.py   # Email sending functions
│       ├── invoice_parser.py  # PDF text extraction
│       ├── llm_service.py     # LLM data extraction
│       └── __init__.py
├── requirements.txt           # Python dependencies
├── .env.example              # Environment variables template
└── README.md                 # This file
```

## Installation

### Prerequisites

- Python 3.8+
- pip or uv package manager

### Setup Steps

1. **Clone the repository**
   ```bash
   cd /var/www/AI/ai_invoice_automation
   ```

2. **Create virtual environment** (optional but recommended)
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   uv pip install -r requirements.txt
   # or
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp .env.example .env
   # Edit .env with your settings
   ```

5. **Run the application**
   ```bash
   python -m app.main
   # or
   uvicorn app.main:app --reload
   ```

The application will start at `http://localhost:8000`

## Configuration

Edit `.env` file with your settings:

```env
# Database
DATABASE_URL=sqlite:///./invoices.db

# Email (Gmail example)
EMAIL_SMTP_HOST=smtp.gmail.com
EMAIL_SMTP_PORT=587
EMAIL_SMTP_USER=your_email@gmail.com
EMAIL_SMTP_PASSWORD=your_app_password
EMAIL_USE_TLS=true
EMAIL_FROM=noreply@example.com

# LLM
LLM_MODEL=gpt-4.1
LLM_API_KEY=your_openai_key

# Logging
LOG_LEVEL=INFO
```

## API Endpoints

### Upload Invoice
**POST** `/upload-invoice`

Upload a PDF invoice for processing.

**Parameters:**
- `email_from` (query): Sender email address (default: "manual@example.com")
- `file` (form): PDF file to upload

**Example:**
```bash
curl -X POST "http://localhost:8000/upload-invoice" \
  -F "file=@invoice.pdf" \
  -F "email_from=user@example.com"
```

**Response:**
```json
{
  "status": "success",
  "record_id": 1,
  "vendor": "Acme Corp",
  "invoice_number": "INV-2024-001",
  "total_amount": 1234.56,
  "is_valid": true,
  "items_count": 5
}
```

### Email Webhook
**POST** `/webhook/email`

Receive invoice from email webhook integration.

**Parameters:**
- `email_from` (query): Sender email
- `email_subject` (query): Email subject
- `attachment` (form): PDF attachment

### List Invoices
**GET** `/invoices`

List processed invoices.

**Parameters:**
- `vendor` (optional): Filter by vendor name
- `limit` (optional): Max results (default: 100)

**Example:**
```bash
curl "http://localhost:8000/invoices?vendor=Acme&limit=10"
```

### Get Invoice Details
**GET** `/invoices/{id}`

Get detailed information about a specific invoice.

**Example:**
```bash
curl "http://localhost:8000/invoices/1"
```

### Health Check
**GET** `/health`

Check application health status.

### API Info
**GET** `/`

Get API documentation and available endpoints.

## Workflow Details

### Processing Steps

1. **Parse Email Attachment**: Extract PDF from email attachment
2. **Extract Invoice Fields**: Use LLM to extract structured data
3. **Validate**: Check data quality and flag suspicious invoices
4. **Conditional Routing**:
   - **Valid**: Save to database → Send success email
   - **Invalid/Suspicious**: Send for human review
5. **Notification**: Send appropriate email to sender/reviewers

### Validation Rules

- Vendor name is required and non-empty
- Invoice number must exist
- Total amount must be > 0
- Invoice date is required
- Line items should be present if total > 0
- Unusually high amounts (>$1M) trigger review
- Missing items for positive total triggers review

### Data Extraction

The LLM service uses pattern matching and heuristics to extract:

- **Vendor Name**: Company/vendor name
- **Invoice Number**: Unique invoice identifier
- **Total Amount**: Invoice total
- **Invoice Date**: Date of invoice
- **Due Date**: Payment due date
- **Line Items**: Individual items with descriptions and amounts

## Development

### Add Custom Validation Rules

Edit `app/graph/nodes.py` in the `validate_invoice()` function:

```python
# Add your custom rules
if some_condition:
    state.is_suspicious = True
    state.review_reason = "Custom reason"
```

### Integrate Real LLM

Replace `extract_invoice_data()` in `app/services/llm_service.py` with actual LLM API calls:

```python
def extract_invoice_data(pdf_text: str) -> Dict[str, Any]:
    # Call OpenAI, Anthropic, or other LLM
    response = client.chat.completions.create(
        model="gpt-4",
        messages=[
            {"role": "system", "content": "Extract invoice data..."},
            {"role": "user", "content": pdf_text}
        ]
    )
    # Parse and return structured data
```

### Add Email OAuth

Enhance `app/services/email_service.py` with OAuth support for Gmail:

```python
# Use google-auth library for OAuth
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google.auth.oauthlib.flow import InstalledAppFlow
```

## Logging

The application uses Python's logging module. Configure log level via `LOG_LEVEL` environment variable:

- `DEBUG`: Detailed diagnostic information
- `INFO`: General information about processing
- `WARNING`: Warning messages
- `ERROR`: Error messages
- `CRITICAL`: Critical errors

Logs are printed to console. Add file logging in `app/main.py` if needed.

## Dependencies

- **fastapi**: Web framework
- **uvicorn**: ASGI server
- **pydantic**: Data validation
- **sqlalchemy**: ORM for database
- **langgraph**: Workflow orchestration
- **pdfplumber**: PDF text extraction
- **python-multipart**: File upload support

## Troubleshooting

### Database Error
```
sqlalchemy.exc.OperationalError: (sqlite3.OperationalError) unable to open database file
```
**Solution**: Ensure the database directory exists and is writable.

### Email Not Sending
```
smtplib.SMTPAuthenticationError: (535, b'5.7.8 Username and password not accepted')
```
**Solution**: Check EMAIL_SMTP_USER and EMAIL_SMTP_PASSWORD. For Gmail, use an app password, not your regular password.

### PDF Parse Error
```
pdfplumber.exceptions.PDFException: Could not extract text
```
**Solution**: The PDF might be encrypted or in a format pdfplumber cannot handle. Try converting to standard PDF first.

## Performance Considerations

- **Database Indexing**: Invoices are indexed by vendor and ID for quick queries
- **Batch Processing**: Can be enhanced to process multiple PDFs in parallel
- **Caching**: Consider caching LLM responses for identical invoices
- **Async Processing**: FastAPI endpoints use async for better concurrency

## Security

- Store sensitive data in `.env` file (not in code)
- Validate file uploads (check file size, MIME type)
- Use HTTPS in production
- Implement authentication for API endpoints
- Add rate limiting to prevent abuse

## Future Enhancements

- [ ] Web UI for reviewing flagged invoices
- [ ] Machine learning model for vendor name deduplication
- [ ] Integration with accounting software (QuickBooks, Xero)
- [ ] Support for invoice images (OCR)
- [ ] Multi-language PDF support
- [ ] Advanced fraud detection
- [ ] Invoice template learning per vendor
- [ ] Batch processing dashboard

## License

[Add your license here]

## Support

For issues, questions, or contributions, please [add contact information].
