#!/bin/bash
# Setup script for DuckDB to DataHub integration

echo "🚀 Setting up DuckDB to DataHub Integration Environment"
echo "=================================================="

# Check if Python 3.11 is available
if command -v python3.11 &> /dev/null; then
    PYTHON_CMD="python3.11"
    echo "✅ Found Python 3.11"
else
    echo "❌ Python 3.11 not found. Installing via Homebrew..."
    if command -v brew &> /dev/null; then
        brew install python@3.11
        PYTHON_CMD="/opt/homebrew/bin/python3.11"
    else
        echo "❌ Homebrew not found. Please install Python 3.11 manually."
        exit 1
    fi
fi

# Check if Docker is available
if ! command -v docker &> /dev/null; then
    echo "❌ Docker not found. Please install Docker Desktop first:"
    echo "   https://www.docker.com/products/docker-desktop/"
    exit 1
fi

# Check if Docker is running
if ! docker info &> /dev/null; then
    echo "❌ Docker is not running. Please start Docker Desktop first."
    exit 1
fi

echo "✅ Docker is available and running"

# Create virtual environment
echo "📦 Creating virtual environment..."
$PYTHON_CMD -m venv venv

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo "⬆️  Upgrading pip..."
pip install --upgrade pip

# Install requirements
echo "📚 Installing requirements..."
pip install -r requirements.txt

# Setup DataHub
echo ""
echo "🚀 Starting DataHub with CLI quickstart..."
echo "=========================================="

# Check if DataHub is already running
if curl -s http://localhost:8080/health > /dev/null 2>&1; then
    echo "✅ DataHub is already running!"
else
    echo "🔄 Starting DataHub quickstart..."
    echo "   This will start DataHub in the background..."
    
    # Start DataHub quickstart in background
    nohup datahub docker quickstart > datahub.log 2>&1 &
    DATAHUB_PID=$!
    
    echo "⏳ Waiting for DataHub to be ready..."
    echo "   This may take 2-3 minutes on first run..."
    
    # Wait for DataHub to be ready
    timeout=180
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -s http://localhost:8080/health > /dev/null 2>&1; then
            echo "✅ DataHub is ready!"
            break
        fi
        echo -n "."
        sleep 2
        counter=$((counter + 2))
    done
    
    if [ $counter -ge $timeout ]; then
        echo "❌ DataHub failed to start within 3 minutes"
        echo "   Check logs with: cat datahub.log"
        echo "   Or try: datahub dockerquickstart"
        exit 1
    fi
fi

echo ""
echo "✅ Setup complete!"
echo ""
echo "🌐 DataHub is running at:"
echo "   - Frontend: http://localhost:9002"
echo "   - GMS API: http://localhost:8080"
echo ""
echo "To activate the environment, run:"
echo "  source venv/bin/activate"
echo ""
echo "To run the test script, run:"
echo "  python test_duckdb_datahub.py"
echo ""
echo "To stop DataHub, run:"
echo "  datahub docker quickstart --stop"
echo "  # Or manually: docker-compose -f ~/.datahub/quickstart/docker-compose.yml down"
