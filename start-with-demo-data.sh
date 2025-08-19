#!/bin/bash

echo "🚀 Starting Fleet Predictive Maintenance Platform with Demo Data"
echo "=================================================="

# Start the services
echo "📦 Starting Docker services..."
docker-compose up -d

# Wait for services to be ready
echo "⏳ Waiting for services to start..."
sleep 30

# Check if backend is ready
echo "🔍 Checking backend health..."
until curl -f http://localhost:8000/health > /dev/null 2>&1; do
    echo "   Backend not ready yet, waiting..."
    sleep 5
done

echo "✅ Backend is ready!"

# Setup demo data
echo "📊 Setting up demo data..."
python3 scripts/setup_demo_data.py

echo ""
echo "🎉 Setup Complete!"
echo "=================================================="
echo "🌐 Frontend Dashboard: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/api/v1/docs"
echo "📈 MLflow: http://localhost:5001"
echo "📊 Grafana: http://localhost:3001 (admin/admin)"
echo "📉 Prometheus: http://localhost:9090"
echo ""
echo "💡 Data simulation is running automatically!"
echo "   New telemetry data is generated every 60 seconds"
echo ""
echo "🛑 To stop: docker-compose down"