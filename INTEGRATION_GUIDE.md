# Fleet Telemetry IoT - Complete Integration Guide

## Overview
This guide provides step-by-step instructions to properly integrate all components of the Fleet Telemetry IoT system including backend, frontend, MLflow, monitoring, and testing.

## Prerequisites
- Docker & Docker Compose installed
- Git installed
- 8GB+ RAM recommended
- Ports 3000, 8000, 5001, 9090, 3001 available

## Quick Start (5 minutes)

### 1. Clone and Setup
```bash
git clone <repository-url>
cd Telemetry-IoT
```

### 2. Environment Setup
```bash
# Copy environment template
cp .env.example .env

# Build and start all services
docker-compose up --build -d
```

### 3. Verify Services
```bash
# Check all services are running
docker-compose ps

# Expected output:
# fleet-postgres   ✅
# fleet-redis      ✅
# fleet-backend    ✅
# fleet-frontend   ✅
# fleet-mlflow     ✅
# fleet-grafana    ✅
# fleet-prometheus ✅
```

## Service URLs
- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **MLflow**: http://localhost:5001
- **Grafana**: http://localhost:3001 (admin/admin)
- **Prometheus**: http://localhost:9090

## Testing the Integration

### 1. Health Check
```bash
# Test backend health
curl http://localhost:8000/health

# Expected response:
{"status":"healthy","timestamp":"2024-..."}
```

### 2. Frontend-Backend Connection
```bash
# Test frontend can reach backend
docker-compose exec frontend curl http://backend:8000/health
```

### 3. Database Connection
```bash
# Test database connectivity
docker-compose exec backend python -c "
from backend.database.connection import engine
from sqlalchemy import text
result = engine.execute(text('SELECT 1')).fetchone()
print('Database connected:', result[0] == 1)
"
```

### 4. MLflow Integration
```bash
# Test MLflow connection
curl http://localhost:5001/api/2.0/mlflow/experiments/list
```

## Manual Testing Steps

### 1. Create Test Vehicle
```bash
# Create a test vehicle
curl -X POST http://localhost:8000/api/vehicles \
  -H "Content-Type: application/json" \
  -d '{
    "vin": "TEST123456789",
    "make": "TestMake",
    "model": "TestModel",
    "year": 2023,
    "mileage": 10000
  }'
```

### 2. Generate Predictions
```bash
# Get predictions for test vehicle
curl http://localhost:8000/api/predictions/vehicle/TEST123456789

# Get all predictions
curl http://localhost:8000/api/predictions/all
```

### 3. Check Monitoring
- Visit Grafana: http://localhost:3001
- Check Prometheus metrics: http://localhost:9090/targets

## Development Workflow

### 1. Making Changes
```bash
# Stop services
docker-compose down

# Make your changes to code

# Rebuild and restart
docker-compose up --build -d
```

### 2. Viewing Logs
```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

### 3. Database Access
```bash
# Access PostgreSQL
docker-compose exec postgres psql -U fleet_user -d fleet_db

# Access Redis
docker-compose exec redis redis-cli
```

## Troubleshooting

### Common Issues

#### 1. Port Conflicts
```bash
# Check what's using ports
lsof -i :3000
lsof -i :8000
```

#### 2. Service Won't Start
```bash
# Check logs
docker-compose logs [service-name]

# Rebuild specific service
docker-compose build [service-name]
docker-compose up -d [service-name]
```

#### 3. Database Connection Issues
```bash
# Reset database
docker-compose down
docker volume rm telemetry-iot_postgres_data
docker-compose up -d
```

### Health Check Script
Save this as `health-check.sh`:
```bash
#!/bin/bash
echo "=== Fleet Telemetry Health Check ==="

# Check services
docker-compose ps

# Test endpoints
echo -e "\n--- Testing Backend ---"
curl -s http://localhost:8000/health | jq .

echo -e "\n--- Testing Frontend ---"
curl -s http://localhost:3000 | head -5

echo -e "\n--- Testing MLflow ---"
curl -s http://localhost:5001 | head -5

echo -e "\n--- Testing Grafana ---"
curl -s http://localhost:3001/api/health | jq .
```

## Performance Testing

### 1. Load Testing
```bash
# Install Apache Bench
# Test prediction endpoint
ab -n 100 -c 10 http://localhost:8000/api/predictions/all
```

### 2. Monitoring Setup
- Grafana dashboards are pre-configured
- Check service metrics at: http://localhost:3001/d/services

## Production Considerations

### 1. Environment Variables
Update `.env` file for production:
```bash
DEBUG=False
POSTGRES_PASSWORD=your-secure-password
REDIS_PASSWORD=your-secure-password
```

### 2. SSL/TLS
For production, add reverse proxy (nginx/traefik) with SSL certificates.

### 3. Scaling
```bash
# Scale backend instances
docker-compose up -d --scale backend=3
```

## API Testing with Postman

Import this collection to test all endpoints:
```
Base URL: http://localhost:8000
Endpoints:
- GET /health
- GET /api/vehicles
- POST /api/vehicles
- GET /api/predictions/vehicle/{vin}
- GET /api/predictions/all
- GET /api/dashboard/metrics
```

## Final Verification Checklist
- [ ] All services running (`docker-compose ps`)
- [ ] Frontend loads at http://localhost:3000
- [ ] Backend API responds at http://localhost:8000/docs
- [ ] MLflow accessible at http://localhost:5001
- [ ] Grafana dashboards at http://localhost:3001
- [ ] Prometheus targets healthy
- [ ] Database migrations complete
- [ ] Test predictions working
- [ ] Monitoring metrics visible

## Support
For issues:
1. Check logs: `docker-compose logs [service]`
2. Verify ports: `netstat -tulpn | grep :[port]`
3. Check README.md for detailed setup
4. Review service-specific documentation in project-structure.md
