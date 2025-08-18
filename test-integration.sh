#!/bin/bash

# Fleet Telemetry IoT - Integration Test Suite
# Comprehensive testing of all integrated components

set -e

echo "🧪 Fleet Telemetry IoT - Integration Test Suite"
echo "==============================================="

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

TOTAL_TESTS=0
PASSED_TESTS=0
FAILED_TESTS=0

# Test result tracking
test_results=()

# Function to run a test
run_test() {
    local test_name=$1
    local test_command=$2
    
    TOTAL_TESTS=$((TOTAL_TESTS + 1))
    echo -e "\n${BLUE}Testing: $test_name${NC}"
    
    if eval "$test_command" >/dev/null 2>&1; then
        echo -e "${GREEN}✅ PASS: $test_name${NC}"
        test_results+=("PASS: $test_name")
        PASSED_TESTS=$((PASSED_TESTS + 1))
        return 0
    else
        echo -e "${RED}❌ FAIL: $test_name${NC}"
        test_results+=("FAIL: $test_name")
        FAILED_TESTS=$((FAILED_TESTS + 1))
        return 1
    fi
}

# Function to test API endpoint
test_api_endpoint() {
    local endpoint=$1
    local expected_status=${2:-200}
    
    local response=$(curl -s -w "%{http_code}" -o /dev/null "$endpoint")
    if [ "$response" = "$expected_status" ]; then
        return 0
    else
        echo "Expected $expected_status, got $response"
        return 1
    fi
}

# Function to test JSON response
test_json_response() {
    local endpoint=$1
    local expected_key=$2
    
    local response=$(curl -s "$endpoint")
    if echo "$response" | jq -e "$expected_key" >/dev/null 2>&1; then
        return 0
    else
        echo "Expected key $expected_key not found in response"
        return 1
    fi
}

echo "🔍 Starting comprehensive integration tests..."

# 1. Service Health Tests
echo -e "\n${YELLOW}=== Service Health Tests ===${NC}"

run_test "PostgreSQL Connection" \
    "docker-compose exec -T postgres pg_isready -U fleet_user -d fleet_db"

run_test "Redis Connection" \
    "docker-compose exec -T redis redis-cli ping | grep -q PONG"

run_test "Backend Health Endpoint" \
    "test_api_endpoint http://localhost:8000/health"

run_test "Frontend Accessibility" \
    "test_api_endpoint http://localhost:3000"

run_test "MLflow Accessibility" \
    "test_api_endpoint http://localhost:5001"

run_test "Grafana Accessibility" \
    "test_api_endpoint http://localhost:3001/api/health"

run_test "Prometheus Accessibility" \
    "test_api_endpoint http://localhost:9090/-/healthy"

# 2. API Functionality Tests
echo -e "\n${YELLOW}=== API Functionality Tests ===${NC}"

# Create test vehicle
TEST_VIN="TEST$(date +%s)"
run_test "Create Vehicle API" \
    "test_api_endpoint 'http://localhost:8000/api/vehicles' -X POST -H 'Content-Type: application/json' -d '{\"vin\":\"$TEST_VIN\",\"make\":\"TestMake\",\"model\":\"TestModel\",\"year\":2023,\"mileage\":10000}'"

run_test "Get Vehicles API" \
    "test_api_endpoint http://localhost:8000/api/vehicles"

run_test "Get Specific Vehicle API" \
    "test_api_endpoint http://localhost:8000/api/vehicles/$TEST_VIN"

run_test "Get Predictions API" \
    "test_api_endpoint http://localhost:8000/api/predictions/all"

run_test "Get Vehicle Predictions API" \
    "test_api_endpoint http://localhost:8000/api/predictions/vehicle/$TEST_VIN"

run_test "Dashboard Metrics API" \
    "test_api_endpoint http://localhost:8000/api/dashboard/metrics"

# 3. Data Validation Tests
echo -e "\n${YELLOW}=== Data Validation Tests ===${NC}"

run_test "Vehicle JSON Response Structure" \
    "test_json_response http://localhost:8000/api/vehicles '.[0].vin'"

run_test "Predictions JSON Response Structure" \
    "test_json_response http://localhost:8000/api/predictions/all '.[0].prediction_id'"

run_test "Dashboard Metrics JSON Structure" \
    "test_json_response http://localhost:8000/api/dashboard/metrics '.total_vehicles'"

# 4. Database Tests
echo -e "\n${YELLOW}=== Database Tests ===${NC}"

run_test "Database Schema Validation" \
    "docker-compose exec -T backend python -c \"
from backend.database.connection import engine
from sqlalchemy import inspect
inspector = inspect(engine)
tables = inspector.get_table_names()
assert 'vehicles' in tables
assert 'predictions' in tables
print('Schema validated')
\""

run_test "Test Data Insertion" \
    "docker-compose exec -T backend python -c \"
from backend.database.connection import SessionLocal
from backend.database.models import Vehicle
from datetime import datetime
db = SessionLocal()
count_before = db.query(Vehicle).count()
test_vehicle = Vehicle(
    vin='INTEGRATION_TEST_$(date +%s)',
    make='IntegrationTest',
    model='TestModel',
    year=2023,
    mileage=5000,
    created_at=datetime.utcnow()
)
db.add(test_vehicle)
db.commit()
count_after = db.query(Vehicle).count()
assert count_after > count_before
db.close()
print('Data insertion test passed')
\""

# 5. MLflow Integration Tests
echo -e "\n${YELLOW}=== MLflow Integration Tests ===${NC}"

run_test "MLflow Experiments API" \
    "test_api_endpoint http://localhost:5001/api/2.0/mlflow/experiments/list"

run_test "MLflow Models Registry" \
    "test_api_endpoint http://localhost:5001/api/2.0/mlflow/registered-models/list"

# 6. Monitoring Tests
echo -e "\n${YELLOW}=== Monitoring Tests ===${NC}"

run_test "Prometheus Metrics Endpoint" \
    "test_api_endpoint http://localhost:8000/metrics"

run_test "Grafana Datasource Connection" \
    "curl -s http://localhost:3001/api/datasources | jq -e '.[] | select(.name==\"Prometheus\") | .access' | grep -q proxy"

# 7. Performance Tests
echo -e "\n${YELLOW}=== Performance Tests ===${NC}"

run_test "API Response Time < 2s" \
    "curl -s -w '%{time_total}' -o /dev/null http://localhost:8000/api/vehicles | awk '{exit (\$1 > 2.0)}'"

run_test "Concurrent Request Handling" \
    "ab -n 10 -c 5 http://localhost:8000/api/vehicles/ | grep -q 'Failed requests:.*0'"

# 8. End-to-End Tests
echo -e "\n${YELLOW}=== End-to-End Tests ===${NC}"

run_test "Frontend-Backend Communication" \
    "docker-compose exec -T frontend curl -s http://backend:8000/health | grep -q healthy"

run_test "Complete Prediction Flow" \
    "docker-compose exec -T backend python -c \"
from backend.services.enhanced_prediction_service import EnhancedPredictionService
from backend.database.connection import SessionLocal
service = EnhancedPredictionService()
db = SessionLocal()
result = service.get_predictions_for_vehicle('$TEST_VIN')
assert result is not None
print('Prediction flow test passed')
\""

# 9. Security Tests
echo -e "\n${YELLOW}=== Security Tests ===${NC}"

run_test "CORS Headers Present" \
    "curl -s -I http://localhost:8000/api/vehicles | grep -q 'Access-Control-Allow-Origin'"

run_test "Rate Limiting Active" \
    "for i in {1..10}; do curl -s http://localhost:8000/api/vehicles > /dev/null; done && curl -s -w '%{http_code}' -o /dev/null http://localhost:8000/api/vehicles | grep -q 429"

# 10. Cleanup Tests
echo -e "\n${YELLOW}=== Cleanup Tests ===${NC}"

run_test "Database Cleanup" \
    "docker-compose exec -T backend python -c \"
from backend.database.connection import SessionLocal
from backend.database.models import Vehicle
db = SessionLocal()
db.query(Vehicle).filter(Vehicle.vin.like('TEST%')).delete()
db.commit()
count = db.query(Vehicle).filter(Vehicle.vin.like('TEST%')).count()
assert count == 0
db.close()
print('Cleanup test passed')
\""

# Final Results
echo -e "\n${YELLOW}=== Test Results Summary ===${NC}"
echo "Total Tests: $TOTAL_TESTS"
echo -e "Passed: ${GREEN}$PASSED_TESTS${NC}"
echo -e "Failed: ${RED}$FAILED_TESTS${NC}"

if [ $FAILED_TESTS -eq 0 ]; then
    echo -e "\n${GREEN}🎉 All integration tests passed!${NC}"
    echo "Your Fleet Telemetry IoT system is fully integrated and ready for use."
else
    echo -e "\n${RED}⚠️  Some tests failed. Check the logs above for details.${NC}"
    echo "Failed tests:"
    for result in "${test_results[@]}"; do
        if [[ $result == FAIL:* ]]; then
            echo "  - $result"
        fi
    done
fi

# Generate test report
cat > test-report.json << EOF
{
    "timestamp": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
    "total_tests": $TOTAL_TESTS,
    "passed": $PASSED_TESTS,
    "failed": $FAILED_TESTS,
    "success_rate": $(( PASSED_TESTS * 100 / TOTAL_TESTS ))%,
    "results": [
$(printf '        "%s"' "${test_results[@]}" | sed 's/$/,/' | sed '$s/,$//')
    ]
}
EOF

echo -e "\n📊 Test report saved to test-report.json"
