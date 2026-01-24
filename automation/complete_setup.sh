#!/bin/bash

echo "=========================================="
echo "Azure Deployment Validator - Complete Setup"
echo "=========================================="

# Step 1: Create virtual environment
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Step 2: Activate virtual environment
echo "🔌 Activating virtual environment..."
source venv/bin/activate

# Step 3: Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Step 4: Install all required packages
echo "📦 Installing all required packages..."
pip install \
    azure-identity \
    azure-mgmt-resource \
    azure-mgmt-web \
    azure-mgmt-storage \
    azure-mgmt-eventhub \
    azure-mgmt-keyvault \
    azure-mgmt-compute \
    azure-mgmt-authorization \
    pymongo \
    python-dotenv \
    autogen-agentchat==0.4.0.dev6 \
    "autogen-ext[openai]==0.4.0.dev6"

echo ""
echo "✅ Python packages installed!"
echo ""

# Step 5: Setup Node.js dependencies for validators
echo "📦 Setting up Node.js validator workspace..."
mkdir -p validator_workspace
cd validator_workspace

if [ ! -f "package.json" ]; then
    cat > package.json << 'NPM'
{
  "name": "azure-validator",
  "version": "1.0.0",
  "dependencies": {
    "@azure/identity": "^4.0.0",
    "@azure/arm-appservice": "^14.0.0",
    "@azure/arm-storage": "^18.0.0",
    "@azure/arm-eventhub": "^5.0.0",
    "@azure/arm-keyvault": "^3.0.0",
    "@azure/arm-compute": "^21.0.0",
    "dotenv": "^16.0.0"
  }
}
NPM
    
    echo "📦 Installing npm packages..."
    npm install
fi

cd ..

echo ""
echo "✅ Node.js packages installed!"
echo ""

# Step 6: Verify installations
echo "🔍 Verifying installations..."
python << PYTHON
try:
    from azure.identity import ClientSecretCredential
    from azure.mgmt.authorization import AuthorizationManagementClient
    from azure.mgmt.resource import ResourceManagementClient
    print("✅ All Azure SDK packages installed correctly")
except ImportError as e:
    print(f"❌ Import error: {e}")
    exit(1)
PYTHON

echo ""
echo "=========================================="
echo "✅ Setup Complete!"
echo "=========================================="
echo ""
echo "Next steps:"
echo "1. Ensure your .env file has correct credentials"
echo "2. Run: source venv/bin/activate"
echo "3. Test policy: python policy_validator.py"
echo "4. Run validator: python main.py"
echo ""

