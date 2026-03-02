QUICK_START.md - Quick Reference Guide
========================================

## 30-Second Setup

```bash
cd /var/www/AI/ai_invoice_automation
./run.sh          # On Windows: run.bat
# Wait for "API running on http://localhost:8000"
```

## Test in Another Terminal

```bash
python client_example.py
```

## Upload an Invoice

```bash
curl -X POST "http://localhost:8000/upload-invoice" \
  -F "file=@invoice.pdf" \
  -F "email_from=user@example.com"
```

## Check Results

```bash
# List invoices
curl http://localhost:8000/invoices

# Get specific invoice
curl http://localhost:8000/invoices/1
```

## Environment Setup

Copy `.env.example` to `.env` and update:

```env
# Email (for notifications)
EMAIL_SMTP_HOST=smtp.gmail.com
EMAIL_SMTP_PORT=587
EMAIL_SMTP_USER=your_email@gmail.com
EMAIL_SMTP_PASSWORD=your_app_password
EMAIL_FROM=noreply@example.com

# Optional: Real LLM
LLM_API_KEY=your_openai_key
```

## Key Files

| File | Purpose |
|------|---------|
| `app/main.py` | API endpoints |
| `app/graph/workflow.py` | Processing pipeline |
| `app/services/invoice_parser.py` | PDF extraction |
| `app/services/llm_service.py` | Data extraction |
| `app/db/database.py` | Database operations |
| `app/config.py` | Configuration |

## Common Tasks

### Customize Validation
Edit `app/graph/nodes.py` → `validate_invoice()` function

### Change Email Settings
Edit `.env` or `app/config.py`

### Add Database Fields
1. Edit `app/db/models.py`
2. Delete `invoices.db`
3. Restart application

### Use Real LLM
Replace implementation in `app/services/llm_service.py` → `extract_invoice_data()`

## Troubleshooting

**Port 8000 already in use?**
```bash
uvicorn app.main:app --port 8001
```

**Database locked?**
```bash
rm invoices.db
# Restart application
```

**Email not working?**
- Check `.env` settings
- For Gmail: use 16-character app password, not regular password
- Enable "Less secure app access" in Gmail settings

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Files to Know

- `requirements.txt` - Dependencies
- `app/` - Main application
- `tests/` - Unit tests
- `client_example.py` - API test script
- `.env` - Configuration (create from `.env.example`)
- `invoices.db` - SQLite database (auto-created)

## Running Tests

```bash
pip install pytest
pytest tests/
```

## Docker (Alternative)

```bash
docker-compose up -d
# Visit http://localhost:8000
```

## Development Mode

The `run.sh`/`run.bat` scripts start in watch mode - changes to Python files auto-reload the server.

## Production Checklist

- [ ] Update `.env` with real credentials
- [ ] Change `database_url` to production database (PostgreSQL)
- [ ] Set `LOG_LEVEL=WARNING` or `ERROR`
- [ ] Configure firewall/security groups
- [ ] Set up HTTPS/SSL
- [ ] Use environment variables for secrets
- [ ] Enable authentication/authorization
- [ ] Set up monitoring and logs

## Support

See `README.md` for detailed documentation
See `IMPLEMENTATION_SUMMARY.md` for technical details
