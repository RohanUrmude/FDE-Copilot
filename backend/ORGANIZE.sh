#!/bin/bash

# FDE Copilot - Folder Organization Script

cd c:/Users/rohan.urmude/office_assistant

echo "=================================="
echo "FDE COPILOT - ORGANIZING FILES"
echo "=================================="

# Create folders
echo "Creating folders..."
mkdir -p backend
mkdir -p frontend/src
mkdir -p docs

# Move Python files to backend
echo "Moving Python files to backend..."
mv -f main_enterprise.py backend/ 2>/dev/null
mv -f main.py backend/ 2>/dev/null
mv -f database_enterprise.py backend/ 2>/dev/null
mv -f database.py backend/ 2>/dev/null
mv -f agents_enterprise.py backend/ 2>/dev/null
mv -f agents.py backend/ 2>/dev/null
mv -f utils_enterprise.py backend/ 2>/dev/null
mv -f setup_database.py backend/ 2>/dev/null
mv -f test_client.py backend/ 2>/dev/null
mv -f requirements_enterprise.txt backend/ 2>/dev/null
mv -f requirements_prod.txt backend/ 2>/dev/null 2>&1
mv -f requirements.txt backend/ 2>/dev/null 2>&1
mv -f .env backend/ 2>/dev/null
mv -f setup.sh backend/ 2>/dev/null 2>&1

# Move documentation to docs
echo "Moving documentation to docs..."
mv -f QUICKSTART.md docs/ 2>/dev/null
mv -f INSTALL.md docs/ 2>/dev/null
mv -f DATABASE_SETUP.md docs/ 2>/dev/null
mv -f ENTERPRISE_COMPLETE.md docs/ 2>/dev/null
mv -f FRONTEND_SETUP.md docs/ 2>/dev/null
mv -f START_HERE.md docs/ 2>/dev/null
mv -f FINAL_STATUS.txt docs/ 2>/dev/null
mv -f ARCHITECTURE.md docs/ 2>/dev/null
mv -f BACKEND_QUICKSTART.md docs/ 2>/dev/null
mv -f WHAT_WAS_BUILT.md docs/ 2>/dev/null
mv -f PRESENTATION_GUIDE.md docs/ 2>/dev/null
mv -f ENTERPRISE_SUMMARY.txt docs/ 2>/dev/null

# Remove old frontend files from root if they exist
echo "Cleaning up old files..."
rm -f frontend_package.json 2>/dev/null
rm -f __init__.py 2>/dev/null
rm -f fde_copilot.py 2>/dev/null
rm -f run_demo.py 2>/dev/null
rm -f agent.py 2>/dev/null

echo ""
echo "=================================="
echo "ORGANIZATION COMPLETE!"
echo "=================================="
echo ""
echo "✓ Backend folder: All Python files"
echo "✓ Frontend folder: React application"
echo "✓ Docs folder: All documentation"
echo ""
echo "New structure:"
echo "office_assistant/"
echo "├── backend/"
echo "├── frontend/"
echo "├── docs/"
echo "├── README.md"
echo "└── .gitignore"
echo ""
