#!/usr/bin/env python3
"""
Dataset Downloader for Fleet Predictive Maintenance Platform
Downloads and prepares the IoT telemetry dataset from reliable sources
"""

import os
import sys
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import requests
from sqlalchemy.orm import Session
import random
import json

# Add the project root directory to the Python path
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.database.connection import SessionLocal, engine
from backend.database.models import Vehicle, VehicleTelemetry, Prediction, Alert, MaintenanceRecord

# Configuration
NUM_VEHICLES = 50
DAYS_OF_DATA = 30
SAMPLING_INTERVAL = 5  # minutes

# Vehicle types and their characteristics
VEHICLE_TYPES = {
    "Heavy Duty Truck": {
        "makes": ["Volvo", "Mercedes-Benz", "MAN", "Scania", "DAF"],
        "models": {
            "Volvo": ["FH16", "FM", "FMX"],
            "Mercedes-Benz": ["Actros", "Arocs", "Atego"],
            "MAN": ["TGX", "TGS", "TGL"],
            "Scania": ["R Series", "S Series", "P Series"],
            "DAF": ["XF", "CF", "LF"]
        },
        "years": range(2020, 2026),
        "normal_ranges": {
            "engine_temp": (85, 105),
            "oil_pressure": (40, 60),
            "rpm": (600, 2200),
            "speed": (0, 90),
            "tire_pressure": (95, 105),
            "battery_voltage": (12, 14.5)
        }
    }
}

def generate_vehicle():
    """Generate a single vehicle record"""
    vehicle_type = "Heavy Duty Truck"
    make = random.choice(VEHICLE_TYPES[vehicle_type]["makes"])
    model = random.choice(VEHICLE_TYPES[vehicle_type]["models"][make])
    year = random.choice(list(VEHICLE_TYPES[vehicle_type]["years"]))
    
    return Vehicle(
        id=f"VIN{random.randint(10000000, 99999999)}",
        license_plate=f"FL{random.randint(1000, 9999)}",
        make=make,
        model=model,
        year=year,
        vehicle_type=vehicle_type,
        status="active",
        last_service_date=datetime.utcnow() - timedelta(days=random.randint(1, 90))
    )

def generate_telemetry(vehicle_id, timestamp, condition="normal"):
    """Generate telemetry data for a vehicle at a specific timestamp"""
    ranges = VEHICLE_TYPES["Heavy Duty Truck"]["normal_ranges"]
    
    # Add some randomness and trends based on condition
    if condition == "degrading":
        engine_temp_offset = random.uniform(10, 20)
        oil_pressure_offset = random.uniform(-15, -5)
        wear_multiplier = 1.5
    else:
        engine_temp_offset = 0
        oil_pressure_offset = 0
        wear_multiplier = 1.0
    
    return VehicleTelemetry(
        vehicle_id=vehicle_id,
        timestamp=timestamp,
        engine_temp=random.uniform(*ranges["engine_temp"]) + engine_temp_offset,
        oil_pressure=random.uniform(*ranges["oil_pressure"]) + oil_pressure_offset,
        rpm=random.randint(*ranges["rpm"]),
        speed=random.uniform(*ranges["speed"]),
        fuel_level=random.uniform(10, 100),
        odometer=random.uniform(50000, 150000),
        latitude=random.uniform(37.7749, 37.8049),  # San Francisco area
        longitude=random.uniform(-122.4194, -122.3894),
        brake_wear=random.uniform(0, 100) * wear_multiplier,
        tire_pressure=random.uniform(*ranges["tire_pressure"]),
        battery_voltage=random.uniform(*ranges["battery_voltage"]),
        dtc_codes="" if random.random() > 0.1 else f"P{random.randint(1000, 9999)}",
        driver_score=random.uniform(60, 100),
        maintenance_required=(condition == "degrading" and random.random() > 0.7)
    )

def generate_prediction(vehicle_id, telemetry):
    """Generate a prediction based on telemetry data"""
    return Prediction(
        vehicle_id=vehicle_id,
        timestamp=telemetry.timestamp,
        prediction_type="failure" if telemetry.maintenance_required else "maintenance",
        prediction_date=telemetry.timestamp + timedelta(days=random.randint(1, 30)),
        confidence_score=random.uniform(0.6, 0.95),
        engine_failure_risk=random.uniform(0, 1),
        transmission_failure_risk=random.uniform(0, 1),
        brake_failure_risk=random.uniform(0, 1),
        battery_failure_risk=random.uniform(0, 1),
        recommended_action=json.dumps({
            "component": random.choice(["engine", "transmission", "brakes", "battery"]),
            "action": random.choice(["inspect", "replace", "repair"]),
            "priority": random.choice(["low", "medium", "high"])
        }),
        estimated_cost=random.uniform(500, 5000),
        urgency_level=random.choice(["low", "medium", "high", "critical"]),
        model_version="v1.0.0",
        model_features=json.dumps(["engine_temp", "oil_pressure", "brake_wear"])
    )

def generate_dataset():
    """Generate and save the complete dataset"""
    print("Generating fleet dataset...")
    
    # Create database session
    db = SessionLocal()
    
    try:
        # Generate vehicles
        print(f"Generating {NUM_VEHICLES} vehicles...")
        vehicles = []
        for _ in range(NUM_VEHICLES):
            vehicle = generate_vehicle()
            vehicles.append(vehicle)
            db.add(vehicle)
        db.commit()
        
        # Generate telemetry data
        print(f"Generating {DAYS_OF_DATA} days of telemetry data...")
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=DAYS_OF_DATA)
        
        for vehicle in vehicles:
            # Randomly assign some vehicles to show degradation
            condition = "degrading" if random.random() < 0.2 else "normal"
            
            current_date = start_date
            while current_date <= end_date:
                # Generate data points at sampling interval
                telemetry = generate_telemetry(vehicle.id, current_date, condition)
                db.add(telemetry)
                
                # Generate predictions for concerning telemetry
                if telemetry.maintenance_required:
                    prediction = generate_prediction(vehicle.id, telemetry)
                    db.add(prediction)
                
                current_date += timedelta(minutes=SAMPLING_INTERVAL)
            
            # Commit per vehicle to avoid memory issues
            db.commit()
        
        print("Dataset generation completed successfully!")
        
    except Exception as e:
        print(f"Error generating dataset: {e}")
        db.rollback()
        raise
    
    finally:
        db.close()

if __name__ == "__main__":
    print("Starting dataset generation...")
    generate_dataset()
    print("Done!")
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from config.settings import DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR

def download_kaggle_dataset():
    """Download dataset from Kaggle using kaggle API"""
    print("📥 Downloading IoT Telemetry Dataset...")
    
    # Create directories
    RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)
    
    # Check if kaggle.json exists
    kaggle_config = Path.home() / ".kaggle" / "kaggle.json"
    if not kaggle_config.exists():
        print("❌ Kaggle API credentials not found!")
        print("Please setup Kaggle API:")
        print("1. Go to https://www.kaggle.com/account")
        print("2. Create new API token")
        print("3. Place kaggle.json in ~/.kaggle/")
        return False
    
    try:
        # Download dataset
        import kaggle
        
        dataset_name = "andradaolteanu/iot-telemetry-data"
        download_path = RAW_DATA_DIR
        
        print(f"Downloading {dataset_name}...")
        kaggle.api.dataset_download_files(
            dataset_name,
            path=str(download_path),
            unzip=True,
            quiet=False
        )
        
        print("✅ Dataset downloaded successfully!")
        return True
        
    except Exception as e:
        print(f"❌ Error downloading dataset: {e}")
        return False

def create_sample_data():
    """Create sample synthetic data for development/testing"""
    print("🔄 Creating sample synthetic data...")
    
    import numpy as np
    from datetime import datetime, timedelta
    
    np.random.seed(42)
    
    # Generate sample data
    n_vehicles = 50
    n_records_per_vehicle = 1000
    
    vehicles = [f"VEH_{i:04d}" for i in range(n_vehicles)]
    
    data = []
    for vehicle in vehicles:
        base_temp = np.random.normal(90, 10)
        base_pressure = np.random.normal(40, 5)
        
        for i in range(n_records_per_vehicle):
            timestamp = datetime.now() - timedelta(days=i/10)
            
            # Simulate sensor readings with some anomalies
            engine_temp = base_temp + np.random.normal(0, 2)
            if np.random.random() < 0.01:  # 1% chance of anomaly
                engine_temp += np.random.normal(20, 5)
                
            oil_pressure = base_pressure + np.random.normal(0, 1)
            rpm = np.random.randint(800, 4000)
            speed = np.random.randint(0, 120)
            fuel_level = np.random.uniform(0, 100)
            
            data.append({
                'vehicle_id': vehicle,
                'timestamp': timestamp,
                'engine_temp': engine_temp,
                'oil_pressure': oil_pressure,
                'rpm': rpm,
                'speed': speed,
                'fuel_level': fuel_level,
                'latitude': np.random.uniform(40.7, 40.8),
                'longitude': np.random.uniform(-74.0, -73.9),
                'brake_wear': np.random.uniform(0, 100),
                'tire_pressure': np.random.uniform(28, 35),
                'battery_voltage': np.random.uniform(11.5, 14.5),
                'maintenance_required': np.random.choice([0, 1], p=[0.95, 0.05])
            })
    
    df = pd.DataFrame(data)
    
    # Save sample data
    sample_file = RAW_DATA_DIR / "sample_vehicle_telemetry.csv"
    df.to_csv(sample_file, index=False)
    
    print(f"✅ Sample data created: {sample_file}")
    print(f"   Records: {len(df)}")
    print(f"   Vehicles: {df['vehicle_id'].nunique()}")
    
    return df

def prepare_dataset():
    """Prepare and validate the dataset"""
    print("📊 Preparing dataset...")
    
    # Check for downloaded data
    raw_files = list(RAW_DATA_DIR.glob("*.csv"))
    
    if not raw_files:
        print("⚠️ No raw data found. Creating sample data...")
        df = create_sample_data()
    else:
        # Load first CSV file found
        df = pd.read_csv(raw_files[0])
        print(f"✅ Loaded {len(df)} records from {raw_files[0].name}")
    
    # Basic data validation
    print("\n📋 Data Summary:")
    print(f"   Total Records: {len(df)}")
    print(f"   Unique Vehicles: {df['vehicle_id'].nunique()}")
    print(f"   Date Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
    print(f"   Features: {len(df.columns)}")
    
    # Save processed version
    processed_file = PROCESSED_DATA_DIR / "vehicle_telemetry_processed.csv"
    df.to_csv(processed_file, index=False)
    
    print(f"✅ Processed data saved: {processed_file}")
    
    return df

if __name__ == "__main__":
    print("🚀 Fleet Predictive Maintenance - Dataset Setup")
    print("=" * 50)
    
    # Try to download real dataset
    success = download_kaggle_dataset()
    
    # Always create sample data as fallback
    df = prepare_dataset()
    
    print("\n✅ Dataset setup complete!")
    print("\nNext steps:")
    print("1. Run: python backend/main.py")
    print("2. Open: http://localhost:8000/docs")
    print("3. View dashboard: http://localhost:3000")
