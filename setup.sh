#!/bin/bash

# Setup Script for AutoGen Azure Assessment Generator
# Run this to set up your environment

set -e  # Exit on error

echo "════════════════════════════════════════════════════════════"
echo "  🤖 AutoGen Azure Assessment Generator - Setup"
echo "════════════════════════════════════════════════════════════"
echo ""

# Check Python version
echo "📌 Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "   ✅ Python $python_version"
echo ""

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "❌ Error: requirements.txt not found!"
    echo "   Please run this script from the project root directory."
    exit 1
fi

# Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
    echo "   ✅ Virtual environment created"
else
    echo "📦 Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate
echo "   ✅ Virtual environment activated"
echo ""

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip > /dev/null 2>&1
echo "   ✅ Pip upgraded"
echo ""

# Install requirements
echo "📥 Installing dependencies..."
echo "   This may take a few minutes..."
pip install -r requirements.txt
echo "   ✅ Dependencies installed"
echo ""

# Create necessary directories
echo "📁 Creating directory structure..."
mkdir -p backend/legacy
mkdir -p frontend
mkdir -p scripts
mkdir -p output
mkdir -p demo_output
echo "   ✅ Directories created"
echo ""

# Check if .env exists
if [ ! -f ".env" ]; then
    echo "⚙️  Creating .env file from template..."
    if [ -f ".env.template" ]; then
        cp .env.template .env
        echo "   ✅ .env file created"
        echo "   ⚠️  IMPORTANT: Please edit .env with your Azure credentials!"
    else
        echo "   ⚠️  .env.template not found, creating minimal .env..."
        cat > .env << 'EOF'
# Azure OpenAI Configuration
AZURE_OPENAI_KEY=your-key-here
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_API_VERSION=2024-12-01-preview
AZURE_OPENAI_DEPLOYMENT=gpt-4o

# AutoGen Configuration
AUTOGEN_MODEL=gpt-4o
AUTOGEN_TEMPERATURE=0.3

# Database (Optional - will use in-memory if not configured)
# DATABASE_CONNECTION_STRING=sqlite:///./azure_assessments.db

# Application Settings
ENVIRONMENT=development
DEBUG=True
EOF
        echo "   ✅ Minimal .env created"
        echo "   ⚠️  IMPORTANT: Please edit .env with your Azure credentials!"
    fi
else
    echo "⚙️  .env file already exists"
fi
echo ""

# Create __init__.py files
echo "🐍 Creating Python package files..."
touch backend/__init__.py
touch frontend/__init__.py
echo "   ✅ Package files created"
echo ""

# Verify installation
echo "✅ Verifying installation..."
python3 -c "import streamlit; print(f'   ✅ Streamlit {streamlit.__version__}')" || echo "   ❌ Streamlit not installed"
python3 -c "import autogen; print('   ✅ AutoGen installed')" || echo "   ⚠️  AutoGen not found (will install from pip)"
echo ""

# Summary
echo "════════════════════════════════════════════════════════════"
echo "  ✅ Setup Complete!"
echo "════════════════════════════════════════════════════════════"
echo ""
echo "📝 Next Steps:"
echo ""
echo "1. Edit .env file with your Azure OpenAI credentials:"
echo "   nano .env"
echo ""
echo "2. Activate the virtual environment (if not already active):"
echo "   source venv/bin/activate"
echo ""
echo "3. Run the application:"
echo "   streamlit run frontend/app.py"
echo "   OR"
echo "   streamlit run frontend/autogen_app.py"
echo ""
echo "4. Try the demo:"
echo "   python quick_start.py"
echo ""
echo "════════════════════════════════════════════════════════════"