#!/bin/bash
# FDE Copilot Setup Script

set -e

echo ""
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  FDE COPILOT: Setup Script                                        ║"
echo "║  Forward Deployed Engineer Copilot - Multi-Agent System           ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Check Python
echo "📍 Checking Python..."
if ! command -v python &> /dev/null; then
    echo "❌ Python not found. Install Python 3.8+ and try again."
    exit 1
fi

PYTHON_VERSION=$(python --version 2>&1 | awk '{print $2}')
echo "✅ Python $PYTHON_VERSION found"
echo ""

# Check PostgreSQL (optional)
echo "📍 Checking PostgreSQL..."
if command -v psql &> /dev/null; then
    echo "✅ PostgreSQL found"
    DB_READY=1
else
    echo "⚠️  PostgreSQL not found (optional)"
    echo "   You can use SQLite for development instead"
    DB_READY=0
fi
echo ""

# Install dependencies
echo "📍 Installing dependencies..."
pip install -q -r requirements_prod.txt
echo "✅ Dependencies installed"
echo ""

# Initialize database
echo "📍 Initializing database..."
python -c "from database import init_db; init_db(); print('✅ Database initialized')"
echo ""

# Test Vertex AI connection
echo "📍 Testing Vertex AI connection..."
python -c """
import os
from dotenv import load_dotenv
load_dotenv()

project = os.getenv('GOOGLE_CLOUD_PROJECT')
location = os.getenv('GOOGLE_CLOUD_LOCATION')

if project and location:
    print(f'✅ Google Cloud configured: {project} ({location})')
else:
    print('⚠️  Google Cloud credentials not found in .env')
"""
echo ""

# Summary
echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║  ✅ SETUP COMPLETE                                                ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""
echo "🚀 Next steps:"
echo ""
echo "  1. Start the API server:"
echo "     python main.py"
echo ""
echo "  2. In a new terminal, run the demo:"
echo "     python test_client.py"
echo ""
echo "  3. Or make API calls:"
echo "     curl http://127.0.0.1:8000/health"
echo ""
echo "📚 Documentation:"
echo "   - BACKEND_QUICKSTART.md  (Setup & deployment)"
echo "   - PRESENTATION_GUIDE.md  (Presentation scripts)"
echo "   - README.md              (Overview & quick reference)"
echo ""
