#!/bin/bash

echo "🚀 Starting Fleet Predictive Maintenance Platform..."

# Stop any existing containers
echo "Stopping existing containers..."
docker-compose down

# Remove old containers and images (optional - uncomment if needed)
# docker-compose down --volumes --remove-orphans
# docker system prune -f

# Build and start all services
echo "Building and starting services..."
docker-compose up --build -d

# Wait for services to start
echo "Waiting for services to initialize..."
sleep 30

# Check service health
echo "Checking service health..."
echo "Backend: http://localhost:8000/health"
curl -f http://localhost:8000/health || echo "❌ Backend not ready"

echo "Frontend: http://localhost:3000"
curl -f http://localhost:3000 || echo "❌ Frontend not ready"

echo "MLflow: http://localhost:5001"
curl -f http://localhost:5001 || echo "❌ MLflow not ready"

echo "Grafana: http://localhost:3001 (admin/admin)"
curl -f http://localhost:3001 || echo "❌ Grafana not ready"

echo "Prometheus: http://localhost:9090"
curl -f http://localhost:9090 || echo "❌ Prometheus not ready"

echo ""
echo "🎉 Application started! Access points:"
echo "📊 Frontend Dashboard: http://localhost:3000"
echo "🔧 Backend API: http://localhost:8000"
echo "📚 API Documentation: http://localhost:8000/api/v1/docs"
echo "🧪 MLflow: http://localhost:5001"
echo "📈 Grafana: http://localhost:3001 (admin/admin)"
echo "📊 Prometheus: http://localhost:9090"
echo ""
echo "To view logs: docker-compose logs -f [service-name]"
echo "To stop: docker-compose down"