#!/usr/bin/env python3
"""Test ML Pipeline with Enhanced Data Simulation"""

import requests
import time
import json
from datetime import datetime

# API endpoints
BASE_URL = "http://localhost:8000"
ENDPOINTS = {
    'health': f"{BASE_URL}/health",
    'vehicles': f"{BASE_URL}/api/vehicles",
    'telemetry': f"{BASE_URL}/api/data-ingestion/telemetry",
    'train': f"{BASE_URL}/api/ml-training/train",
    'predict': f"{BASE_URL}/api/predictions/predict",
    'anomaly_rate': f"{BASE_URL}/api/data-ingestion/set-anomaly-rate"
}

def test_system_health():
    """Test if all services are running"""
    print("🔍 Testing system health...")
    
    try:
        response = requests.get(ENDPOINTS['health'])
        if response.status_code == 200:
            print("✅ Backend API is healthy")
            return True
        else:
            print(f"❌ Backend API unhealthy: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Cannot connect to backend: {e}")
        return False

def test_data_simulation():
    """Test enhanced data simulation"""
    print("📊 Testing enhanced data simulation...")
    
    try:
        # Set high anomaly rate for testing
        response = requests.post(ENDPOINTS['anomaly_rate'], json={"rate": 0.3})
        if response.status_code == 200:
            print("✅ Anomaly rate set to 30%")
        
        # Wait for some data to be generated
        print("⏳ Waiting for telemetry data generation...")
        time.sleep(45)
        
        # Check if telemetry data exists
        response = requests.get(ENDPOINTS['telemetry'])
        if response.status_code == 200:
            data = response.json()
            if data.get('total_records', 0) > 0:
                print(f"✅ Generated {data['total_records']} telemetry records")
                return True
            else:
                print("❌ No telemetry data found")
                return False
        else:
            print(f"❌ Failed to fetch telemetry data: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Data simulation test failed: {e}")
        return False

def test_ml_training():
    """Test ML training pipeline with anomalous data"""
    print("🤖 Testing ML training pipeline...")
    
    try:
        # Start training
        response = requests.post(ENDPOINTS['train'], json={
            "use_enhanced_features": True,
            "hyperparameter_tuning": False,  # Faster for testing
            "components": ["engine_failure", "brake_failure"]
        })
        
        if response.status_code == 200:
            result = response.json()
            print("✅ ML training completed successfully")
            
            # Check training results
            if 'models_trained' in result:
                for model in result['models_trained']:
                    component = model.get('component', 'unknown')
                    auc_score = model.get('auc_score', 0)
                    print(f"   📈 {component}: AUC = {auc_score:.3f}")
            
            return True
        else:
            print(f"❌ ML training failed: {response.status_code}")
            print(f"Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ ML training test failed: {e}")
        return False

def test_predictions():
    """Test prediction service"""
    print("🔮 Testing prediction service...")
    
    try:
        # Get vehicles first
        response = requests.get(ENDPOINTS['vehicles'])
        if response.status_code != 200:
            print("❌ Cannot fetch vehicles")
            return False
        
        vehicles = response.json()
        if not vehicles:
            print("❌ No vehicles found")
            return False
        
        vehicle_id = vehicles[0]['id']
        
        # Make prediction
        response = requests.post(ENDPOINTS['predict'], json={
            "vehicle_id": vehicle_id,
            "components": ["engine_failure", "brake_failure"]
        })
        
        if response.status_code == 200:
            predictions = response.json()
            print("✅ Predictions generated successfully")
            
            for component, prediction in predictions.items():
                if isinstance(prediction, dict):
                    risk_score = prediction.get('risk_score', 0)
                    print(f"   🎯 {component}: Risk = {risk_score:.3f}")
            
            return True
        else:
            print(f"❌ Prediction failed: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Prediction test failed: {e}")
        return False

def trigger_failure_simulation():
    """Trigger specific failure patterns for testing"""
    print("⚠️ Triggering failure simulations...")
    
    try:
        # Get vehicles
        response = requests.get(ENDPOINTS['vehicles'])
        vehicles = response.json()
        
        if vehicles:
            vehicle_id = vehicles[0]['id']
            
            # Trigger engine failure
            response = requests.post(f"{BASE_URL}/api/data-ingestion/trigger-failure", json={
                "vehicle_id": vehicle_id,
                "failure_type": "engine_failure"
            })
            
            if response.status_code == 200:
                print(f"✅ Triggered engine failure for vehicle {vehicle_id}")
                return True
        
        return False
        
    except Exception as e:
        print(f"❌ Failure simulation failed: {e}")
        return False

def main():
    """Run complete ML pipeline test"""
    print("🧪 Starting Enhanced ML Pipeline Test")
    print("=" * 50)
    
    tests = [
        ("System Health", test_system_health),
        ("Data Simulation", test_data_simulation),
        ("Failure Simulation", trigger_failure_simulation),
        ("ML Training", test_ml_training),
        ("Predictions", test_predictions)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n📋 Running: {test_name}")
        success = test_func()
        results.append((test_name, success))
        
        if not success:
            print(f"⚠️ {test_name} failed, continuing with other tests...")
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    
    passed = sum(1 for _, success in results if success)
    total = len(results)
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"   {status} {test_name}")
    
    print(f"\n🎯 Overall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! ML pipeline is working correctly.")
    else:
        print("⚠️ Some tests failed. Check the logs above for details.")

if __name__ == "__main__":
    main()