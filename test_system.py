#!/usr/bin/env python3
"""Simple system test using curl commands"""

import subprocess
import time
import json

def run_curl(url, method="GET", data=None):
    """Run curl command and return response"""
    cmd = ["curl", "-s"]
    
    if method == "POST":
        cmd.extend(["-X", "POST", "-H", "Content-Type: application/json"])
        if data:
            cmd.extend(["-d", json.dumps(data)])
    
    cmd.append(url)
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", "Timeout"

def test_system():
    """Test the system components"""
    print("🧪 Testing Enhanced Fleet Predictive Maintenance System")
    print("=" * 60)
    
    # Test API health
    print("\n🔍 Testing API Health...")
    success, response, error = run_curl("http://localhost:8000/health")
    if success:
        data = json.loads(response)
        print(f"✅ API Health: {data.get('status', 'unknown')}")
        print(f"   Data Simulation: {data.get('data_simulation_enabled', False)}")
    else:
        print(f"❌ API Health failed: {error}")
        return
    
    # Test vehicles endpoint
    print("\n🚗 Testing Vehicles...")
    success, response, error = run_curl("http://localhost:8000/api/vehicles")
    if success:
        vehicles = json.loads(response)
        if isinstance(vehicles, list):
            print(f"✅ Found {len(vehicles)} vehicles")
            for vehicle in vehicles[:3]:
                print(f"   - {vehicle['make']} {vehicle['model']} ({vehicle['license_plate']})")
        else:
            print(f"✅ Vehicles response: {vehicles}")
    else:
        print(f"❌ Vehicles test failed: {error}")
    
    # Wait for telemetry data
    print("\n📊 Waiting for telemetry data generation...")
    time.sleep(60)
    
    # Test telemetry data
    print("\n📈 Testing Telemetry Data...")
    success, response, error = run_curl("http://localhost:8000/api/data-ingestion/telemetry")
    if success:
        data = json.loads(response)
        total_records = data.get('total_records', 0)
        print(f"✅ Generated {total_records} telemetry records")
        
        if total_records > 0:
            print("   Recent telemetry sample:")
            recent = data.get('recent_data', [])
            if recent:
                sample = recent[0]
                print(f"   - Vehicle: {sample.get('vehicle_id', 'N/A')}")
                print(f"   - Engine Temp: {sample.get('engine_temp', 'N/A')}°F")
                print(f"   - Oil Pressure: {sample.get('oil_pressure', 'N/A')} PSI")
                print(f"   - Maintenance Required: {sample.get('maintenance_required', False)}")
    else:
        print(f"❌ Telemetry test failed: {error}")
    
    # Test ML training (simplified)
    print("\n🤖 Testing ML Training...")
    training_data = {
        "use_enhanced_features": True,
        "hyperparameter_tuning": False,
        "components": ["engine_failure"]
    }
    success, response, error = run_curl("http://localhost:8000/api/ml-training/train", "POST", training_data)
    if success:
        try:
            result = json.loads(response)
            print("✅ ML Training completed")
            if 'models_trained' in result:
                for model in result['models_trained']:
                    component = model.get('component', 'unknown')
                    auc_score = model.get('auc_score', 0)
                    print(f"   - {component}: AUC = {auc_score:.3f}")
        except json.JSONDecodeError:
            print(f"✅ ML Training started (response: {response[:100]}...)")
    else:
        print(f"❌ ML Training failed: {error}")
    
    print("\n🎉 System test completed!")
    print("\n📋 Service URLs:")
    print("   🌐 Frontend Dashboard: http://localhost:3000")
    print("   🔧 Backend API: http://localhost:8000")
    print("   📊 API Documentation: http://localhost:8000/docs")
    print("   🧪 MLflow: http://localhost:5001")
    print("   📈 Grafana: http://localhost:3001 (admin/admin)")

if __name__ == "__main__":
    test_system()