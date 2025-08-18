#!/bin/bash

# Fleet Telemetry IoT - Quick Start Script
# This script sets up and tests the complete integrated system

set -e

echo "🚀 Fleet Telemetry IoT - Quick Start"
echo "===================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check prerequisites
echo "📋 Checking prerequisites..."
if ! command_exists docker; then
    echo -e "${RED}❌ Docker is not installed. Please install Docker first.${NC}"
    exit 1
fi

if ! command_exists docker-compose; then
    echo -e "${RED}❌ Docker Compose is not installed. Please install Docker Compose first.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Prerequisites met${NC}"

# Build and start services
echo "🏗️  Building and starting services..."
docker-compose down --remove-orphans 2>/dev/null || true
docker-compose build --no-cache
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Health checks
echo "🔍 Running health checks..."

# Check PostgreSQL
echo "Checking PostgreSQL..."
until docker-compose exec -T postgres pg_isready -U fleet_user -d fleet_db; do
    echo "Waiting for PostgreSQL..."
    sleep 5
done
echo -e "${GREEN}✅ PostgreSQL ready${NC}"

# Check Redis
echo "Checking Redis..."
until docker-compose exec -T redis redis-cli ping | grep -q PONG; do
    echo "Waiting for Redis..."
    sleep 5
done
echo -e "${GREEN}✅ Redis ready${NC}"

# Check Backend
echo "Checking Backend API..."
until curl -s http://localhost:8000/health > /dev/null; do
    echo "Waiting for Backend..."
    sleep 5
done
echo -e "${GREEN}✅ Backend ready${NC}"

# Check Frontend
echo "Checking Frontend..."
until curl -s http://localhost:3000 > /dev/null; do
    echo "Waiting for Frontend..."
    sleep 5
done
echo -e "${GREEN}✅ Frontend ready${NC}"

# Check MLflow
echo "Checking MLflow..."
until curl -s http://localhost:5001 > /dev/null; do
    echo "Waiting for MLflow..."
    sleep 5
done
echo -e "${GREEN}✅ MLflow ready${NC}"

# Check Grafana
echo "Checking Grafana..."
until curl -s http://localhost:3001/api/health > /dev/null; do
    echo "Waiting for Grafana..."
    sleep 5
done
echo -e "${GREEN}✅ Grafana ready${NC}"

# Initialize database
echo "🗄️  Initializing database..."
docker-compose exec -T backend python scripts/init_db.py

# Run basic tests
echo "🧪 Running basic tests..."
docker-compose exec -T backend python -m pytest backend/tests/test_hello.py -v

# Create test data
echo "📊 Creating test data..."
docker-compose exec -T backend python -c "
from backend.database.connection import SessionLocal
from backend.database.models import Vehicle
from datetime import datetime

db = SessionLocal()
test_vehicle = Vehicle(
    vin='TEST123456789',
    make='TestMake',
    model='TestModel',
    year=2023,
    mileage=10000,
    created_at=datetime.utcnow()
)
db.add(test_vehicle)
db.commit()
db.close()
print('Test vehicle created')
"

# Test predictions
echo "🔮 Testing predictions..."
PREDICTION_RESPONSE=$(curl -s http://localhost:8000/api/predictions/vehicle/TEST123456789)
echo "Prediction response: $PREDICTION_RESPONSE"

# Final status
echo ""
echo "🎉 System Integration Complete!"
echo "=============================="
echo -e "${GREEN}✅ All services are running and integrated${NC}"
echo ""
echo "🔗 Service URLs:"
echo "   Frontend: http://localhost:3000"
echo "   Backend API: http://localhost:8000/docs"
echo "   MLflow: http://localhost:5001"
echo "   Grafana: http://localhost:3001 (admin/admin)"
echo "   Prometheus: http://localhost:9090"
echo ""
echo "📋 Next steps:"
echo "   1. Open http://localhost:3000 in your browser"
echo "   2. Check API documentation at http://localhost:8000/docs"
echo "   3. Monitor services at http://localhost:3001"
echo ""
echo "🛠️  Useful commands:"
echo "   View logs: docker-compose logs -f [service]"
echo "   Stop all: docker-compose down"
echo "   Restart: docker-compose restart [service]"
echo ""
echo "🧪 Run integration tests: ./test-integration.sh"
