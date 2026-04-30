#!/bin/bash
# ORP Calculator - Mac Startup Script
# Double-click this file to launch the app

cd "$(dirname "$0")"

echo "========================================="
echo "  ORP Calculator - Starting Up..."
echo "========================================="
echo ""

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not installed."
    echo "   Please install it from https://www.python.org/downloads/"
    echo ""
    read -p "Press Enter to exit..."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Setting up virtual environment (first time only)..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "📦 Installing dependencies..."
pip install -r requirements.txt --quiet

echo ""
echo "✅ Starting ORP Calculator..."
echo "   Opening in your browser at http://localhost:8501"
echo "   Press Ctrl+C to stop the app."
echo ""

# Launch the app
streamlit run app.py --server.port 8501
