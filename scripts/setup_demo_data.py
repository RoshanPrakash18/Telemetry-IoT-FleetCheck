#!/usr/bin/env python3
"""
Setup demo data for the Fleet Predictive Maintenance system
Creates sample vehicles and starts data simulation
"""
import sys
import asyncio
from pathlib import Path
from datetime import datetime

# Add project root to Python path
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.database.connection import get_db, create_tables
from backend.database.models import Vehicle
from backend.services.data_simulator import simulator

def create_sample_vehicles():
    """Create sample fleet vehicles"""
    print("Creating sample vehicles...")
    
    sample_vehicles = [
        {
            "id": "FL-001",
            "license_plate": "FL-001",
            "make": "Ford",
            "model": "F-150",
            "year": 2023,
            "vehicle_type": "truck",
            "status": "active"
        },
        {
            "id": "FL-002", 
            "license_plate": "FL-002",
            "make": "Chevrolet",
            "model": "Silverado",
            "year": 2022,
            "vehicle_type": "truck",
            "status": "active"
        },
        {
            "id": "FL-003",
            "license_plate": "FL-003", 
            "make": "Ram",
            "model": "1500",
            "year": 2023,
            "vehicle_type": "truck",
            "status": "active"
        },
        {
            "id": "FL-004",
            "license_plate": "FL-004",
            "make": "Ford",
            "model": "Transit",
            "year": 2022,
            "vehicle_type": "van",
            "status": "active"
        },
        {
            "id": "FL-005",
            "license_plate": "FL-005",
            "make": "Mercedes",
            "model": "Sprinter",
            "year": 2023,
            "vehicle_type": "van", 
            "status": "active"
        }
    ]
    
    try:
        db = next(get_db())
        
        # Check if vehicles already exist
        existing_count = db.query(Vehicle).count()
        if existing_count > 0:
            print(f"Found {existing_count} existing vehicles, skipping creation")
            return
        
        # Create vehicles
        for vehicle_data in sample_vehicles:
            vehicle = Vehicle(**vehicle_data)
            db.add(vehicle)
        
        db.commit()
        print(f"Created {len(sample_vehicles)} sample vehicles")
        
        # List created vehicles
        vehicles = db.query(Vehicle).all()
        for vehicle in vehicles:
            print(f"  - {vehicle.id}: {vehicle.year} {vehicle.make} {vehicle.model}")
            
    except Exception as e:
        print(f"Error creating vehicles: {e}")
    finally:
        db.close()

async def start_simulation():
    """Start the telemetry data simulation"""
    print("Starting telemetry data simulation...")
    print("Data will be generated every 60 seconds")
    print("Press Ctrl+C to stop")
    
    try:
        await simulator.start_simulation(interval_seconds=60)
    except KeyboardInterrupt:
        print("\nStopping simulation...")
        simulator.stop_simulation()

def main():
    """Main setup function"""
    print("=== Fleet Predictive Maintenance Demo Setup ===")
    
    # Create database tables
    print("Creating database tables...")
    create_tables()
    
    # Create sample vehicles
    create_sample_vehicles()
    
    # Ask user if they want to start simulation
    response = input("\nStart telemetry data simulation? (y/n): ").lower().strip()
    if response in ['y', 'yes']:
        asyncio.run(start_simulation())
    else:
        print("Setup complete! You can start the simulation later by running:")
        print("python scripts/setup_demo_data.py")

if __name__ == "__main__":
    main()