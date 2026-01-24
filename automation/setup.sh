#!/bin/bash

echo "🚀 Complete Setup"

# 1. Uninstall old versions
echo "1. Cleaning old installations..."
pip uninstall autogen-agentchat autogen-ext autogen-core pymongo -y 2>/dev/null

# 2. Install fresh
echo "2. Installing packages..."
pip install "autogen-agentchat>=0.2.0"
pip install "autogen-ext[openai]"
pip install openai tiktoken python-dotenv fastapi uvicorn

# 3. Verify .env
echo "3. Checking .env file..."
if [ ! -f .env ]; then
    echo "Creating .env template..."
    cat > .env << 'EOF'
AZURE_OPENAI_ENDPOINT=https://dspyaccount.openai.azure.com/
AZURE_OPENAI_API_KEY=your-key-here
AZURE_OPENAI_DEPLOYMENT=gpt-4o-mini
AZURE_OPENAI_API_VERSION=2024-12-01-preview
EOF
    echo "⚠️ Edit .env with your actual API key!"
fi

# 4. Test
echo "4. Testing configuration..."
python config.py

echo "✅ Setup complete!"
