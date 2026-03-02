#!/bin/bash
# run.sh - Start the AI Invoice Automation application

set -e

echo "🚀 AI Invoice Automation - Starting..."

# Check if .env exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from .env.example..."
    if [ -f .env.example ]; then
        cp .env.example .env
        echo "✓ .env created (please update with your settings)"
    else
        echo "✗ .env.example not found!"
        exit 1
    fi
fi

# Check if venv exists, create if not
if [ ! -d venv ]; then
    echo "📦 Creating virtual environment..."
    python -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install/update dependencies
echo "📚 Installing dependencies..."
uv pip install -r requirements.txt 2>/dev/null || pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
python -c "from app.db.database import init_db; init_db()"

# Start application
echo "✅ Starting application on http://localhost:8000"
echo "📖 API documentation: http://localhost:8000/docs"
echo ""

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
