# API Testing Guide - Fleet Predictive Maintenance Platform

## 🧪 Complete API Testing Reference

### Quick Test Commands

#### 1. Health Check
```bash
curl -X GET http://localhost:8000/health | jq .
```
**Expected Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-08-18T11:37:19.207283",
  "version": "1.0.0",
  "environment": "development"
}
```

#### 2. System Information
```bash
curl -X GET http://localhost:8000/ | jq .
```
**Expected Response:**
```json
{
  "name": "Fleet Predictive Maintenance Platform",
  "version": "1.0.0",
  "description": "Fleet Predictive Maintenance Platform API",
  "docs": "/api/v1/docs",
  "health": "/api/v1/health",
  "status": "operational"
}
```

#### 3. Vehicles Endpoint
```bash
curl -X GET http://localhost:8000/api/v1/vehicles | jq .
```

#### 4. Dashboard Data
```bash
curl -X GET http://localhost:8000/api/v1/dashboard | jq .
```

#### 5. Predictions
```bash
curl -X GET http://localhost:8000/api/v1/predictions | jq .
```

#### 6. Alerts
```bash
curl -X GET http://localhost:8000/api/v1/alerts | jq .
```

#### 7. Prometheus Metrics
```bash
curl -X GET http://localhost:8000/metrics
```

---

## 🌐 Frontend Testing Guide

### Accessing the Frontend
1. **Main Dashboard**: http://localhost:3000
2. **What you should see**:
   - "Fleet Predictive Maintenance Dashboard" header
   - "Welcome to the IoT Telemetry Application" message
   - Clean, responsive interface

### Frontend Features to Test
1. **Navigation**: Check if all menu items work
2. **Data Loading**: Verify data displays correctly
3. **Responsive Design**: Test on different screen sizes
4. **Interactive Elements**: Test buttons, forms, charts

---

## 🔧 Service-by-Service Testing

### Backend API (Port 8000)
```bash
# Test all endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/vehicles
curl http://localhost:8000/api/v1/predictions
curl http://localhost:8000/api/v1/alerts
curl http://localhost:8000/api/v1/dashboard
```

### Frontend (Port 3000)
```bash
# Check if frontend is serving
curl -I http://localhost:3000
# Should return: HTTP/1.1 200 OK
```

### MLflow (Port 5001)
```bash
# Check MLflow status
curl -I http://localhost:5001
# Should return: HTTP/1.1 200 OK
```

### Grafana (Port 3001)
```bash
# Check Grafana (will redirect to login)
curl -I http://localhost:3001
# Should return: HTTP/1.1 302 Found
```

### Prometheus (Port 9090)
```bash
# Check Prometheus (will redirect)
curl -I http://localhost:9090
# Should return: HTTP/1.1 302 Found
```

---

## 📊 Interactive Testing with Swagger UI

### Access Swagger UI
1. Open: http://localhost:8000/api/v1/docs
2. You'll see interactive API documentation

### How to Test Endpoints
1. **Expand any endpoint** (e.g., GET /api/v1/vehicles)
2. **Click "Try it out"**
3. **Fill in parameters** (if required)
4. **Click "Execute"**
5. **View the response**

### Available Endpoints in Swagger
- `/health` - Health check
- `/api/v1/vehicles` - Vehicle management
- `/api/v1/predictions` - Prediction data
- `/api/v1/alerts` - Alert management
- `/api/v1/dashboard` - Dashboard data

---

## 🧪 Automated Testing Script

### Create Test Script
```bash
#!/bin/bash
echo "🧪 Testing Fleet API..."

# Test health endpoint
echo "1. Health Check:"
curl -s http://localhost:8000/health | jq .

# Test root endpoint
echo -e "\n2. System Info:"
curl -s http://localhost:8000/ | jq .

# Test vehicles
echo -e "\n3. Vehicles:"
curl -s http://localhost:8000/api/v1/vehicles | jq .

# Test dashboard
echo -e "\n4. Dashboard:"
curl -s http://localhost:8000/api/v1/dashboard | jq .

# Test predictions
echo -e "\n5. Predictions:"
curl -s http://localhost:8000/api/v1/predictions | jq .

# Test alerts
echo -e "\n6. Alerts:"
curl -s http://localhost:8000/api/v1/alerts | jq .

echo -e "\n✅ API Testing Complete!"
```

### Run the Test
```bash
# Save as test-api.sh and run
chmod +x test-api.sh
./test-api.sh
```

---

## 🔍 Database Testing

### PostgreSQL Connection Test
```bash
# Connect to database
docker exec -it fleet-postgres psql -U fleet_user -d fleet_db

# List tables
\dt

# Check connection
SELECT version();

# Exit
\q
```

### Redis Connection Test
```bash
# Connect to Redis
docker exec -it fleet-redis redis-cli

# Test connection
ping
# Should return: PONG

# Exit
exit
```

---

## 📈 Performance Testing

### Load Testing with curl
```bash
# Test multiple requests
for i in {1..10}; do
  curl -s http://localhost:8000/health > /dev/null
  echo "Request $i completed"
done
```

### Response Time Testing
```bash
# Measure response time
curl -w "@curl-format.txt" -o /dev/null -s http://localhost:8000/health
```

Create `curl-format.txt`:
```
     time_namelookup:  %{time_namelookup}\n
        time_connect:  %{time_connect}\n
     time_appconnect:  %{time_appconnect}\n
    time_pretransfer:  %{time_pretransfer}\n
       time_redirect:  %{time_redirect}\n
  time_starttransfer:  %{time_starttransfer}\n
                     ----------\n
          time_total:  %{time_total}\n
```

---

## 🚨 Error Testing

### Test Invalid Endpoints
```bash
# Should return 404
curl -I http://localhost:8000/invalid-endpoint

# Should return 404
curl -I http://localhost:8000/api/v1/invalid
```

### Test Malformed Requests
```bash
# Test with invalid JSON (if POST endpoints exist)
curl -X POST http://localhost:8000/api/v1/vehicles \
  -H "Content-Type: application/json" \
  -d '{"invalid": json}'
```

---

## 📝 Test Results Documentation

### Expected Successful Responses
- **Health Check**: Status 200, JSON with "healthy" status
- **System Info**: Status 200, JSON with system information
- **API Endpoints**: Status 200, JSON data or empty arrays
- **Frontend**: Status 200, HTML content
- **Swagger UI**: Status 200, Interactive documentation

### Common Error Responses
- **404 Not Found**: Invalid endpoint
- **500 Internal Server Error**: Server issue
- **503 Service Unavailable**: Service down

---

## 🎯 Testing Checklist

### ✅ Basic Functionality
- [ ] Backend health check responds
- [ ] Frontend loads in browser
- [ ] API documentation accessible
- [ ] Database connection works
- [ ] Redis connection works

### ✅ API Endpoints
- [ ] GET /health returns 200
- [ ] GET / returns system info
- [ ] GET /api/v1/vehicles responds
- [ ] GET /api/v1/dashboard responds
- [ ] GET /api/v1/predictions responds
- [ ] GET /api/v1/alerts responds

### ✅ Services
- [ ] Frontend accessible at :3000
- [ ] Backend API at :8000
- [ ] MLflow at :5001
- [ ] Grafana at :3001
- [ ] Prometheus at :9090

### ✅ Integration
- [ ] Frontend can call backend APIs
- [ ] Backend can connect to database
- [ ] Metrics are being collected
- [ ] Logs are being generated

---

## 🔧 Troubleshooting Test Issues

### If API Tests Fail
1. Check if backend is running: `docker-compose ps`
2. Check backend logs: `docker-compose logs backend`
3. Verify port 8000 is not blocked
4. Restart backend: `docker-compose restart backend`

### If Frontend Tests Fail
1. Check if frontend is running: `docker-compose ps`
2. Check frontend logs: `docker-compose logs frontend`
3. Verify port 3000 is not blocked
4. Rebuild frontend: `docker-compose up --build -d frontend`

### If Database Tests Fail
1. Check database status: `docker-compose logs postgres`
2. Verify database health: `docker exec fleet-postgres pg_isready`
3. Restart database: `docker-compose restart postgres`