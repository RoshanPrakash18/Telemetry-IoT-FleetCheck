# Fleet Predictive Maintenance IoT Platform - Complete User Guide

## 🚀 Quick Start

### Starting the Application
```bash
# Navigate to project directory
cd "Telemetry IoT"

# Start all services
./start-application.sh

# Or manually:
docker-compose up -d
```

### Stopping the Application
```bash
# Stop all services
docker-compose down

# Stop and remove volumes (clean reset)
docker-compose down --volumes
```

---

## 🌐 Service Access Guide

### 1. Frontend Dashboard (Main Application)
- **URL**: http://localhost:3000
- **Purpose**: Main user interface for fleet monitoring
- **Features**:
  - Vehicle fleet overview
  - Real-time telemetry data
  - Predictive maintenance alerts
  - Performance dashboards
- **Authentication**: None required
- **Status**: ✅ Working (as shown in your screenshot)

### 2. Backend API
- **URL**: http://localhost:8000
- **Purpose**: REST API for all backend operations
- **Key Endpoints**:
  - Health: `GET /health`
  - Vehicles: `GET /api/v1/vehicles`
  - Predictions: `GET /api/v1/predictions`
  - Alerts: `GET /api/v1/alerts`
  - Dashboard: `GET /api/v1/dashboard`
- **Authentication**: None required for development

### 3. API Documentation (Swagger UI)
- **URL**: http://localhost:8000/api/v1/docs
- **Purpose**: Interactive API documentation
- **Features**:
  - Test API endpoints directly
  - View request/response schemas
  - Download OpenAPI specification
- **How to Use**:
  1. Open URL in browser
  2. Expand any endpoint
  3. Click "Try it out"
  4. Execute requests

### 4. MLflow Experiment Tracking
- **URL**: http://localhost:5001
- **Purpose**: Machine learning model tracking
- **Features**:
  - Model versioning
  - Experiment comparison
  - Model metrics visualization
  - Model deployment tracking
- **Authentication**: None required

### 5. Grafana Monitoring
- **URL**: http://localhost:3001
- **Purpose**: System monitoring and visualization
- **Credentials**:
  - Username: `admin`
  - Password: `admin`
- **Features**:
  - System metrics dashboards
  - Custom visualizations
  - Alert management
  - Data source configuration

### 6. Prometheus Metrics
- **URL**: http://localhost:9090
- **Purpose**: Metrics collection and querying
- **Features**:
  - Query metrics data
  - Create custom queries
  - View system performance
- **Authentication**: None required

---

## 🧪 Testing Your System

### Method 1: Web Browser Testing
1. **Frontend Dashboard**:
   ```
   http://localhost:3000
   ```
   - Should show "Fleet Predictive Maintenance Dashboard"
   - Verify page loads without errors

2. **API Documentation**:
   ```
   http://localhost:8000/api/v1/docs
   ```
   - Interactive Swagger UI
   - Test endpoints directly

3. **Health Check**:
   ```
   http://localhost:8000/health
   ```
   - Should return JSON with status "healthy"

### Method 2: Command Line Testing
```bash
# Test API health
curl http://localhost:8000/health

# Test vehicles endpoint
curl http://localhost:8000/api/v1/vehicles

# Test dashboard data
curl http://localhost:8000/api/v1/dashboard

# Test predictions
curl http://localhost:8000/api/v1/predictions
```

### Method 3: Automated Testing
```bash
# Run comprehensive test
./test-application.sh

# Check service logs
docker-compose logs -f backend
docker-compose logs -f frontend
```

---

## 📊 Data Flow and Architecture

### System Components
1. **Frontend (React)** → User Interface
2. **Backend (FastAPI)** → Business Logic & API
3. **PostgreSQL** → Primary Database
4. **Redis** → Caching Layer
5. **Kafka** → Message Streaming
6. **MLflow** → ML Model Management
7. **Prometheus** → Metrics Collection
8. **Grafana** → Monitoring Dashboards

### Data Flow
```
IoT Sensors → Kafka → Backend API → PostgreSQL
                ↓
            ML Models → Predictions → Alerts
                ↓
            Frontend Dashboard ← API ← Database
```

---

## 🔧 Development Workflow

### Adding New Features
1. **Backend Changes**:
   ```bash
   # Edit backend code
   # Rebuild backend
   docker-compose up --build -d backend
   ```

2. **Frontend Changes**:
   ```bash
   # Edit frontend code
   # Rebuild frontend
   docker-compose up --build -d frontend
   ```

### Viewing Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres
```

### Database Access
```bash
# Connect to PostgreSQL
docker exec -it fleet-postgres psql -U fleet_user -d fleet_db

# Connect to Redis
docker exec -it fleet-redis redis-cli
```

---

## 🚨 Troubleshooting

### Common Issues

1. **Port Already in Use**:
   ```bash
   # Check what's using the port
   lsof -i :3000
   lsof -i :8000
   
   # Kill process if needed
   kill -9 <PID>
   ```

2. **Services Not Starting**:
   ```bash
   # Check Docker status
   docker ps -a
   
   # Restart specific service
   docker-compose restart backend
   ```

3. **Database Connection Issues**:
   ```bash
   # Check database health
   docker exec fleet-postgres pg_isready -U fleet_user -d fleet_db
   
   # Reset database
   docker-compose down --volumes
   docker-compose up -d
   ```

4. **Frontend Not Loading**:
   ```bash
   # Check frontend logs
   docker-compose logs frontend
   
   # Rebuild frontend
   docker-compose up --build -d frontend
   ```

### Service Health Checks
```bash
# Backend health
curl http://localhost:8000/health

# Frontend accessibility
curl http://localhost:3000

# Database connection
docker exec fleet-postgres pg_isready -U fleet_user -d fleet_db

# Redis connection
docker exec fleet-redis redis-cli ping
```

---

## 📈 Monitoring and Metrics

### Grafana Setup
1. Access: http://localhost:3001
2. Login: admin/admin
3. Add data sources:
   - Prometheus: http://prometheus:9090
   - PostgreSQL: host=postgres, database=fleet_db

### Prometheus Queries
- HTTP requests: `http_requests_total`
- Response time: `http_request_duration_seconds`
- System metrics: `up`, `cpu_usage`, `memory_usage`

### MLflow Usage
1. Access: http://localhost:5001
2. Track experiments
3. Compare model performance
4. Deploy models

---

## 🔐 Security Notes

### Development Environment
- No authentication required
- All services accessible locally
- Default passwords used

### Production Considerations
- Enable authentication
- Use environment variables for secrets
- Configure SSL/TLS
- Set up proper firewall rules
- Use secure passwords

---

## 📝 API Reference

### Core Endpoints
- `GET /health` - System health check
- `GET /api/v1/vehicles` - List all vehicles
- `GET /api/v1/vehicles/{id}` - Get specific vehicle
- `GET /api/v1/predictions` - Get predictions
- `GET /api/v1/alerts` - Get active alerts
- `GET /api/v1/dashboard` - Dashboard data

### Response Format
```json
{
  "status": "success",
  "data": {...},
  "timestamp": "2025-01-01T00:00:00Z"
}
```

---

## 🎯 Next Steps

1. **Explore the Frontend**: Navigate through different sections
2. **Test API Endpoints**: Use Swagger UI to test functionality
3. **Monitor System**: Check Grafana dashboards
4. **View Experiments**: Explore MLflow for ML tracking
5. **Customize**: Modify code and rebuild services

---

## 📞 Support

For issues or questions:
1. Check logs: `docker-compose logs [service-name]`
2. Verify service status: `docker-compose ps`
3. Restart services: `docker-compose restart [service-name]`
4. Full reset: `docker-compose down --volumes && docker-compose up -d`