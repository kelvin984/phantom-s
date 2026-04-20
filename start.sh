#!/bin/bash
# PhantomGuard AI - Quick Start Script
# Usage: bash start.sh

echo "╔════════════════════════════════════════════════════════════════════╗"
echo "║                 🔐 PHANTOMGUARD AI - QUICK START                    ║"
echo "╚════════════════════════════════════════════════════════════════════╝"
echo ""

# Color codes
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check Python installation
echo -e "${BLUE}[1/6]${NC} Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}✗ Python 3 not found. Please install Python 3.8+${NC}"
    exit 1
fi
PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
echo -e "${GREEN}✓ Python${NC} $PYTHON_VERSION found"
echo ""

# Create virtual environment
echo -e "${BLUE}[2/6]${NC} Setting up virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo -e "${GREEN}✓ Virtual environment created${NC}"
else
    echo -e "${GREEN}✓ Virtual environment already exists${NC}"
fi
source venv/bin/activate
echo ""

# Install dependencies
echo -e "${BLUE}[3/6]${NC} Installing dependencies..."
pip install --quiet -r requirements.txt
echo -e "${GREEN}✓ Dependencies installed${NC}"
echo ""

# Create directories
echo -e "${BLUE}[4/6]${NC} Creating storage directories..."
mkdir -p storage/encrypted_files
mkdir -p storage/logs
mkdir -p storage/sessions
mkdir -p database
echo -e "${GREEN}✓ Directory structure created${NC}"
echo ""

# Initialize database
echo -e "${BLUE}[5/6]${NC} Initializing database..."
python3 -c "from database.db_manager import DatabaseManager; db = DatabaseManager()" 2>/dev/null
echo -e "${GREEN}✓ Database initialized${NC}"
echo ""

# Start backend
echo -e "${BLUE}[6/6]${NC} Starting backend server..."
echo ""
echo -e "${YELLOW}╔═══════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${YELLOW}║${NC}              🚀 Backend running on http://localhost:5000         ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}                                                                 ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}   📂 Open frontend in browser:                                   ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}      file://$(pwd)/frontend/index.html                           ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}                                                                 ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}   Or run in new terminal:                                       ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}      cd frontend && python3 -m http.server 8000                ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}      Then visit: http://localhost:8000                         ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}                                                                 ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}   📝 Test Account:                                              ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}      Email: test@phantom.io                                    ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}      Password: Test@123456!                                    ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}                                                                 ${YELLOW}║${NC}"
echo -e "${YELLOW}║${NC}   Press Ctrl+C to stop server                                  ${YELLOW}║${NC}"
echo -e "${YELLOW}╚═══════════════════════════════════════════════════════════════════╝${NC}"
echo ""

cd backend
python3 app.py
