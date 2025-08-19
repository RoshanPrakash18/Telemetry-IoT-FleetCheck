#!/usr/bin/env python3
"""
Database initialization script for Fleet Predictive Maintenance Platform
"""
import sys
import os
from pathlib import Path

# Add the project root directory to the Python path
project_root = str(Path(__file__).resolve().parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from sqlalchemy import create_engine
from backend.database.models import Base, Vehicle
from backend.config.settings import DATABASE_URL
from datetime import datetime

def init_database():
    """Initialize database with tables and demo data"""
    print("🔄 Initializing database...")
    
    # Create engine
    engine = create_engine(DATABASE_URL, echo=True)
    
    # Create all tables
    print("📊 Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("✅ Database tables created successfully!")
    
    # Create demo vehicles
    from sqlalchemy.orm import sessionmaker
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    
    db = SessionLocal()
    try:
        # Check if vehicles already exist
        existing = db.query(Vehicle).first()
        if not existing:
            vehicles = [
                Vehicle(
                    id='FLEET001',
                    license_plate='ABC-123',
                    make='Ford',
                    model='Transit',
                    year=2022,
                    vehicle_type='Van',
                    status='Active'
                ),
                Vehicle(
                    id='FLEET002', 
                    license_plate='XYZ-789',
                    make='Mercedes',
                    model='Sprinter',
                    year=2023,
                    vehicle_type='Van',
                    status='Active'
                ),
                Vehicle(
                    id='FLEET003',
                    license_plate='DEF-456',
                    make='Volvo',
                    model='FH16',
                    year=2021,
                    vehicle_type='Truck',
                    status='Active'
                )
            ]
            
            db.add_all(vehicles)
            db.commit()
            print('✅ Demo vehicles created successfully!')
        else:
            print('✅ Vehicles already exist in database')
    finally:
        db.close()
    
    print("🎉 Database initialization complete!")

if __name__ == "__main__":
    init_database()