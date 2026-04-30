#!/bin/bash
# ORP Calculator - Mac Launcher
# Double-click this file to open the app

cd "$(dirname "$0")"

echo "========================================="
echo "  ORP Calculator - Starting..."
echo "========================================="
echo ""

# ─── Check if Python 3 is installed ───
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 is not found. Attempting to install..."
    echo ""

    # Check if Homebrew is installed
    if command -v brew &> /dev/null; then
        echo "📦 Installing Python via Homebrew..."
        brew install python3
    else
        echo "📦 Homebrew not found. Installing Homebrew first..."
        /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

        # Add Homebrew to PATH for this session
        if [ -f "/opt/homebrew/bin/brew" ]; then
            eval "$(/opt/homebrew/bin/brew shellenv)"
        elif [ -f "/usr/local/bin/brew" ]; then
            eval "$(/usr/local/bin/brew shellenv)"
        fi

        echo "📦 Now installing Python..."
        brew install python3
    fi

    # Verify installation
    if ! command -v python3 &> /dev/null; then
        echo ""
        echo "❌ Python installation failed."
        echo "   Please install manually from https://www.python.org/downloads/"
        read -p "Press Enter to exit..."
        exit 1
    fi

    echo "✅ Python installed successfully!"
    echo ""
fi

echo "Python version: $(python3 --version)"
echo ""

# ─── Create virtual environment if it doesn't exist ───
if [ ! -d "venv" ]; then
    echo "📦 Setting up virtual environment (first time only)..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies if needed
pip install -r requirements.txt --quiet

echo ""
echo "✅ Starting ORP Calculator..."
echo "   Opening in your browser at http://localhost:8501"
echo "   Press Ctrl+C to stop the app."
echo ""

# Open browser automatically
sleep 2 && open http://localhost:8501 &

# Launch the app
streamlit run app.py --server.port 8501 --server.headless true
