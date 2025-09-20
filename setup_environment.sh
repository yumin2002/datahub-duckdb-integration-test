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
echo "🐳 Setting up DataHub with Docker..."
echo "====================================="

# Check if DataHub is already running
if docker ps | grep -q "datahub-gms-quickstart-1"; then
    echo "✅ DataHub is already running!"
else
    echo "🔄 Starting DataHub containers..."
    
    # Create a simple docker-compose.yml for DataHub
    cat > docker-compose.yml << 'EOF'
version: '3.8'
services:
  datahub-gms:
    image: acryldata/datahub-gms:v1.2.0
    ports:
      - "8080:8080"
    environment:
      - DATAHUB_ROOT_MONITORING_EMITTER_TYPE=noop
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8080/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s

  datahub-frontend:
    image: acryldata/datahub-frontend-react:v1.2.0
    ports:
      - "9002:9002"
    environment:
      - REACT_APP_GMS_HOST=localhost
      - REACT_APP_GMS_PORT=8080
    depends_on:
      datahub-gms:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:9002/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 40s
EOF

    # Start DataHub containers
    docker-compose up -d
    
    echo "⏳ Waiting for DataHub to be ready..."
    echo "   This may take 2-3 minutes on first run..."
    
    # Wait for DataHub to be ready
    timeout=180
    counter=0
    while [ $counter -lt $timeout ]; do
        if curl -s http://localhost:8080/health > /dev/null 2>&1; then
            echo "✅ DataHub GMS is ready!"
            break
        fi
        echo -n "."
        sleep 2
        counter=$((counter + 2))
    done
    
    if [ $counter -ge $timeout ]; then
        echo "❌ DataHub failed to start within 3 minutes"
        echo "   Check logs with: docker-compose logs"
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
echo "  docker-compose down"
