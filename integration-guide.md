# Fleet Telemetry IoT - Complete Integration Guide

## Overview
This guide provides comprehensive instructions for integrating all components of the Fleet Telemetry IoT system, including backend services, frontend applications, ML models, and monitoring infrastructure.

## Prerequisites
- Docker and Docker Compose installed
- Python 3.8+ installed
- Node.js 16+ installed
- 8GB+ RAM recommended
- 20GB+ free disk space

## Quick Start (Recommended)
```bash
# Make scripts executable
chmod +x quick-start.sh test-integration.sh

# Run the complete setup
./quick-start.sh
```

## Manual Integration Steps

### 1. Environment Setup
```bash
# Clone repository
git clone <repository-url>
cd fleet-telemetry-iot

# Create environment file
cp .env.example .env
# Edit .env with your configuration
```

### 2. Infrastructure Services
```bash
# Start core infrastructure
docker-compose up -d postgres redis

# Initialize databases
docker-compose exec backend python scripts/init_db.py
```

### 3. Backend Services
```bash
# Install backend dependencies
cd backend
pip install -r requirements.txt

# Start backend services
docker-compose up -d backend mlflow
```

### 4. Frontend Application
```bash
# Install frontend dependencies
cd frontend
npm install

# Start frontend
docker-compose up -d frontend
```

### 5. Monitoring Stack
```bash
# Start monitoring services
docker-compose up -d prometheus grafana

# Configure Grafana dashboards
./scripts/setup-grafana.sh
```

## Component Integration Details

### Backend API Integration
- **Base URL**: http://localhost:8000
- **Health Check**: http://localhost:8000/health
- **API Documentation**: http://localhost:8000/docs

### Frontend Integration
- **Base URL**: http://localhost:3000
- **API Proxy**: Configured to backend:8000
- **WebSocket**: Real-time updates via Socket.IO

### MLflow Integration
- **Base URL**: http://localhost:5001
- **Model Registry**: http://localhost:5001/#/models
- **Experiments**: http://localhost:5001/#/experiments

### Monitoring Integration
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **Metrics Endpoint**: http://localhost:8000/metrics

## Testing Integration

### Automated Testing
```bash
# Run integration tests
./test-integration.sh

# Run specific test categories
./test-integration.sh --category=api
./test-integration.sh --category=database
./test-integration.sh --category=monitoring
```

### Manual Testing
```bash
# Test API endpoints
curl http://localhost:8000/api/vehicles

# Test database connection
docker-compose exec postgres psql -U fleet_user -d fleet_db -c "SELECT COUNT(*) FROM vehicles;"

# Test MLflow
curl http://localhost:5001/api/2.0/mlflow/experiments/list
```

## Configuration Management

### Environment Variables
```bash
# Core services
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=fleet_db
POSTGRES_USER=fleet_user
POSTGRES_PASSWORD=fleet_password

# Redis
REDIS_HOST=redis
REDIS_PORT=6379

# MLflow
MLFLOW_TRACKING_URI=http://mlflow:5001
MLFLOW_S3_ENDPOINT_URL=http://minio:9000

# Monitoring
PROMETHEUS_URL=http://prometheus:9090
GRAFANA_URL=http://grafana:3001
```

### Service Configuration
- **Backend**: `backend/config/settings.py`
- **Frontend**: `frontend/src/config.js`
- **Monitoring**: `monitoring/prometheus/prometheus.yml`

## Data Integration

### Database Schema
```sql
-- Vehicles table
CREATE TABLE vehicles (
    vin VARCHAR(17) PRIMARY KEY,
    make VARCHAR(50),
    model VARCHAR(50),
    year INTEGER,
    mileage INTEGER,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Predictions table
CREATE TABLE predictions (
    prediction_id SERIAL PRIMARY KEY,
    vin VARCHAR(17) REFERENCES vehicles(vin),
    prediction_date TIMESTAMP DEFAULT NOW(),
    maintenance_type VARCHAR(50),
    probability FLOAT,
    estimated_cost FLOAT
);
```

### Data Pipeline
1. **Data Ingestion**: Raw data → PostgreSQL
2. **Processing**: Scheduled jobs → ML models
3. **Storage**: Processed data → MLflow
4. **Serving**: Predictions → API endpoints

## Security Integration

### Authentication
- JWT tokens for API access
- Role-based access control
- API key management

### Network Security
- Internal service communication via Docker networks
- External access through reverse proxy
- SSL/TLS termination at load balancer

## Monitoring and Alerting

### Metrics Collection
- **Application Metrics**: Custom business metrics
- **System Metrics**: CPU, memory, disk usage
- **Database Metrics**: Query performance, connection pool
- **ML Metrics**: Model accuracy, prediction latency

### Alert Rules
```yaml
# Example alert rules
- alert: HighErrorRate
  expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.1
  for: 5m
  annotations:
    summary: "High error rate detected"
```

## Troubleshooting

### Common Issues

#### Service Startup Failures
```bash
# Check service logs
docker-compose logs backend
docker-compose logs frontend

# Restart specific service
docker-compose restart backend
```

#### Database Connection Issues
```bash
# Check database status
docker-compose exec postgres pg_isready -U fleet_user

# Reset database
docker-compose down
docker volume rm fleet-telemetry-iot_postgres_data
docker-compose up -d postgres
```

#### MLflow Model Issues
```bash
# Check model registry
docker-compose exec backend python -c "
from backend.ml.model_registry import ModelRegistry
registry = ModelRegistry()
print(registry.list_models())
"
```

### Debug Mode
```bash
# Enable debug logging
export LOG_LEVEL=DEBUG

# Start services in debug mode
docker-compose -f docker-compose.yml -f docker-compose.debug.yml up
```

## Performance Optimization

### Database Optimization
- Connection pooling
- Query optimization
- Index creation
- Partitioning strategies

### API Optimization
- Response caching
- Rate limiting
- Pagination
- Compression

### ML Optimization
- Model caching
- Batch predictions
- A/B testing
- Feature store

## Scaling Considerations

### Horizontal Scaling
- Load balancer configuration
- Service discovery
- Database read replicas
- Cache distribution

### Vertical Scaling
- Resource allocation
- Memory optimization
- CPU optimization
- Storage optimization

## Backup and Recovery

### Database Backup
```bash
# Create backup
docker-compose exec postgres pg_dump -U fleet_user fleet_db > backup.sql

# Restore backup
docker-compose exec -T postgres psql -U fleet_user -d fleet_db < backup.sql
```

### ML Model Backup
```bash
# Export models
docker-compose exec backend python -c "
from backend.ml.model_registry import ModelRegistry
registry = ModelRegistry()
registry.export_models('/tmp/models')
"
```

## Maintenance Procedures

### Regular Tasks
- Database cleanup
- Model retraining
- Log rotation
- Security updates

### Monitoring Tasks
- Check service health
- Review alerts
- Analyze performance metrics
- Update dashboards

## Support and Documentation

### API Documentation
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Monitoring Dashboards
- Grafana: http://localhost:3001
- Default dashboards: Service Overview, Database Performance, ML Metrics

### Getting Help
- GitHub Issues: [Repository Issues](https://github.com/your-org/fleet-telemetry-iot/issues)
- Documentation: [Wiki](https://github.com/your-org/fleet-telemetry-iot/wiki)
- Community: [Discussions](https://github.com/your-org/fleet-telemetry-iot/discussions)

## Next Steps

1. **Production Deployment**: Follow the production deployment guide
2. **Custom Integrations**: Add custom data sources and models
3. **Advanced Monitoring**: Set up custom alerts and dashboards
4. **Performance Tuning**: Optimize for your specific use case

## Quick Commands Reference

```bash
# Start all services
docker-compose up -d

# Stop all services
docker-compose down

# View logs
docker-compose logs -f backend

# Restart services
docker-compose restart backend frontend

# Update services
docker-compose pull && docker-compose up -d

# Clean up
docker-compose down -v
docker system prune -a
