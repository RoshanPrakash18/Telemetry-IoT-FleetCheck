"""
Vehicle Telemetry Data Simulator
Generates realistic sensor data for fleet vehicles
"""
import asyncio
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any
import logging
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Vehicle, VehicleTelemetry

logger = logging.getLogger(__name__)

class VehicleSimulator:
    """Simulates realistic vehicle telemetry data"""
    
    def __init__(self):
        self.running = False
        self.vehicles = []
        
    async def start_simulation(self, interval_seconds: int = 30):
        """Start generating telemetry data at specified intervals"""
        self.running = True
        logger.info(f"Starting vehicle data simulation (interval: {interval_seconds}s)")
        
        while self.running:
            try:
                await self.generate_telemetry_batch()
                await asyncio.sleep(interval_seconds)
            except Exception as e:
                logger.error(f"Error in simulation: {e}")
                await asyncio.sleep(5)
    
    def stop_simulation(self):
        """Stop the data simulation"""
        self.running = False
        logger.info("Stopping vehicle data simulation")
    
    async def generate_telemetry_batch(self):
        """Generate telemetry data for all vehicles"""
        try:
            db = next(get_db())
            
            # Get all vehicles
            vehicles = db.query(Vehicle).all()
            if not vehicles:
                logger.warning("No vehicles found for simulation")
                return
            
            telemetry_records = []
            current_time = datetime.utcnow()
            
            for vehicle in vehicles:
                telemetry_data = self.generate_vehicle_telemetry(vehicle.id, current_time)
                telemetry_records.append(VehicleTelemetry(**telemetry_data))
            
            # Bulk insert telemetry data
            db.add_all(telemetry_records)
            db.commit()
            
            logger.info(f"Generated {len(telemetry_records)} telemetry records")
            
        except Exception as e:
            logger.error(f"Error generating telemetry batch: {e}")
        finally:
            db.close()
    
    def generate_vehicle_telemetry(self, vehicle_id: str, timestamp: datetime) -> Dict[str, Any]:
        """Generate realistic telemetry data for a single vehicle"""
        
        # Base values with realistic ranges
        base_values = {
            'engine_temp': random.uniform(180, 220),  # °F
            'oil_pressure': random.uniform(30, 50),   # PSI
            'rpm': random.randint(800, 3000),         # RPM
            'speed': random.uniform(0, 75),           # MPH
            'fuel_level': random.uniform(10, 100),    # %
            'brake_wear': random.uniform(0, 80),      # %
            'tire_pressure': random.uniform(28, 35),  # PSI
            'battery_voltage': random.uniform(12.0, 14.5),  # V
            'driver_score': random.uniform(70, 95)    # Score
        }
        
        # Add some realistic correlations and variations
        if base_values['speed'] > 60:
            base_values['engine_temp'] += random.uniform(5, 15)
            base_values['rpm'] += random.randint(200, 800)
        
        if base_values['engine_temp'] > 210:
            base_values['oil_pressure'] -= random.uniform(2, 8)
        
        # Generate GPS coordinates (simulate movement in a region)
        # Using coordinates around a typical fleet operation area
        base_lat, base_lon = 40.7128, -74.0060  # NYC area
        lat_offset = random.uniform(-0.1, 0.1)
        lon_offset = random.uniform(-0.1, 0.1)
        
        return {
            'vehicle_id': vehicle_id,
            'timestamp': timestamp,
            'engine_temp': round(base_values['engine_temp'], 1),
            'oil_pressure': round(base_values['oil_pressure'], 1),
            'rpm': base_values['rpm'],
            'speed': round(base_values['speed'], 1),
            'fuel_level': round(base_values['fuel_level'], 1),
            'latitude': round(base_lat + lat_offset, 6),
            'longitude': round(base_lon + lon_offset, 6),
            'brake_wear': round(base_values['brake_wear'], 1),
            'tire_pressure': round(base_values['tire_pressure'], 1),
            'battery_voltage': round(base_values['battery_voltage'], 2),
            'driver_score': round(base_values['driver_score'], 1),
            'maintenance_required': base_values['engine_temp'] > 215 or base_values['oil_pressure'] < 25
        }

# Global simulator instance
simulator = VehicleSimulator()

async def start_data_simulation():
    """Start the background data simulation"""
    await simulator.start_simulation(interval_seconds=60)  # Generate data every minute

def stop_data_simulation():
    """Stop the background data simulation"""
    simulator.stop_simulation()