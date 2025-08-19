#!/bin/bash

echo "🧪 Testing Fleet API Endpoints..."

echo "1. Health Check:"
curl -s http://localhost:8000/health | jq .

echo -e "\n2. Root Info:"
curl -s http://localhost:8000/ | jq .

echo -e "\n3. Vehicles Endpoint:"
curl -s http://localhost:8000/api/v1/vehicles | jq .

echo -e "\n4. Dashboard Data:"
curl -s http://localhost:8000/api/v1/dashboard | jq .

echo -e "\n5. Predictions Endpoint:"
curl -s http://localhost:8000/api/v1/predictions | jq .

echo -e "\n6. Alerts Endpoint:"
curl -s http://localhost:8000/api/v1/alerts | jq .

echo -e "\n7. Prometheus Metrics:"
curl -s http://localhost:8000/metrics | head -10