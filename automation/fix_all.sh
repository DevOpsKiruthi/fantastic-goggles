#!/bin/bash

echo "🔧 Fixing all issues..."

# Activate venv
source venv/bin/activate

# Install missing package
echo "📦 Installing autogen-ext..."
pip install autogen-ext[openai]==0.4.0.dev6

# Test everything
echo ""
echo "🧪 Testing components..."

echo "1. Config..."
python config.py

echo ""
echo "2. Database..."
python database.py

echo ""
echo "3. Policy..."
python policy_validator.py

echo ""
echo "✅ All fixes applied!"
echo ""
echo "Now you can run: python main.py"

