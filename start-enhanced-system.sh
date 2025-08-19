#!/bin/bash

# Enhanced Fleet Predictive Maintenance System Startup
echo "🚀 Starting Enhanced Fleet Predictive Maintenance System..."

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ Docker is not running. Please start Docker first."
    exit 1
fi

# Clean up any existing containers
echo "🧹 Cleaning up existing containers..."
docker-compose down -v

# Build and start all services
echo "🏗️ Building and starting services..."
docker-compose up -d --build

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check service health
echo "🔍 Checking service health..."
services=("postgres" "redis" "backend" "frontend" "kafka" "mlflow")

for service in "${services[@]}"; do
    if docker-compose ps | grep -q "$service.*Up"; then
        echo "✅ $service is running"
    else
        echo "❌ $service failed to start"
    fi
done

# Initialize database with demo data
echo "🗄️ Setting up demo data..."
docker-compose exec backend python -c "
import asyncio
from backend.database.connection import create_tables, get_db
from backend.database.models import Vehicle
from datetime import datetime
import uuid

# Create tables
create_tables()

# Add demo vehicles
db = next(get_db())
demo_vehicles = [
    Vehicle(
        id=str(uuid.uuid4()),
        make='Ford',
        model='Transit',
        year=2020,
        vin='1FTBW2CM5LKA12345',
        license_plate='FL001',
        status='active',
        created_at=datetime.utcnow()
    ),
    Vehicle(
        id=str(uuid.uuid4()),
        make='Mercedes',
        model='Sprinter',
        year=2021,
        vin='WD3PE8CC5M5123456',
        license_plate='FL002',
        status='active',
        created_at=datetime.utcnow()
    ),
    Vehicle(
        id=str(uuid.uuid4()),
        make='Chevrolet',
        model='Express',
        year=2019,
        vin='1GCWGBFG5K1234567',
        license_plate='FL003',
        status='active',
        created_at=datetime.utcnow()
    )
]

for vehicle in demo_vehicles:
    db.add(vehicle)
db.commit()
db.close()
print('Demo vehicles created successfully')
"

# Start enhanced data simulation
echo "📊 Starting enhanced data simulation..."
docker-compose exec -d backend python -c "
import asyncio
from backend.services.enhanced_data_simulator import start_enhanced_data_simulation, set_anomaly_rate

# Set anomaly rate for training data
set_anomaly_rate(0.2)  # 20% anomalous data

# Start simulation
asyncio.run(start_enhanced_data_simulation())
"

echo "🎉 System startup complete!"
echo ""
echo "📋 Service URLs:"
echo "   🌐 Frontend Dashboard: http://localhost:3000"
echo "   🔧 Backend API: http://localhost:8000"
echo "   📊 API Documentation: http://localhost:8000/docs"
echo "   🧪 MLflow: http://localhost:5001"
echo "   📈 Grafana: http://localhost:3001 (admin/admin)"
echo "   🔍 Prometheus: http://localhost:9090"
echo ""
echo "🔄 Enhanced data simulation is running with 20% anomaly rate"
echo "📈 ML training pipeline ready for anomaly detection"
echo ""
echo "To stop the system: docker-compose down"