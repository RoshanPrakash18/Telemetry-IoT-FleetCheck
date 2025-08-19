#!/bin/bash

echo "🧪 Testing Fleet Predictive Maintenance Platform..."

# Test Backend API
echo "Testing Backend API..."
echo "1. Health Check:"
curl -s http://localhost:8000/health | jq '.' || echo "❌ Health check failed"

echo -e "\n2. Root endpoint:"
curl -s http://localhost:8000/ | jq '.' || echo "❌ Root endpoint failed"

echo -e "\n3. API Documentation:"
curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/api/v1/docs
echo " - API Docs status"

# Test Frontend
echo -e "\n\nTesting Frontend..."
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3000)
echo "Frontend status: $FRONTEND_STATUS"

# Test MLflow
echo -e "\nTesting MLflow..."
MLFLOW_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5001)
echo "MLflow status: $MLFLOW_STATUS"

# Test Grafana
echo -e "\nTesting Grafana..."
GRAFANA_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:3001)
echo "Grafana status: $GRAFANA_STATUS"

# Test Prometheus
echo -e "\nTesting Prometheus..."
PROMETHEUS_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:9090)
echo "Prometheus status: $PROMETHEUS_STATUS"

# Test Database Connection
echo -e "\nTesting Database Connection..."
docker exec fleet-postgres pg_isready -U fleet_user -d fleet_db && echo "✅ Database is ready" || echo "❌ Database connection failed"

# Test Redis Connection
echo -e "\nTesting Redis Connection..."
docker exec fleet-redis redis-cli ping && echo "✅ Redis is ready" || echo "❌ Redis connection failed"

echo -e "\n🎯 Test Summary:"
echo "Backend API: $([ "$?" -eq 0 ] && echo "✅" || echo "❌")"
echo "Frontend: $([ "$FRONTEND_STATUS" -eq 200 ] && echo "✅" || echo "❌")"
echo "MLflow: $([ "$MLFLOW_STATUS" -eq 200 ] && echo "✅" || echo "❌")"
echo "Grafana: $([ "$GRAFANA_STATUS" -eq 200 ] && echo "✅" || echo "❌")"
echo "Prometheus: $([ "$PROMETHEUS_STATUS" -eq 200 ] && echo "✅" || echo "❌")"