#!/bin/bash

# Battery Literature GraphRAG Pipeline Setup Script

echo "🔋 Setting up Battery Literature GraphRAG Pipeline..."

# Create virtual environment
echo "📦 Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Install dependencies
echo "📥 Installing Python dependencies..."
pip install --upgrade pip
pip install -r requirements.txt

# Create .env file if not exists
if [ ! -f .env ]; then
    echo "⚙️  Creating .env file..."
    cp .env.example .env
    echo "⚠️  Please edit .env file with your configuration"
fi

# Create data directories
echo "📁 Creating data directories..."
mkdir -p data/raw
mkdir -p data/processed
mkdir -p data/logs

echo "✅ Basic setup complete!"
echo "Next steps:"
echo "1. Edit .env file with your configuration"
echo "2. Run 'docker-compose up -d' from infrastructure/ directory"
echo "3. Start building your pipeline step by step" 