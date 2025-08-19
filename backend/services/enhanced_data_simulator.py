"""Enhanced Vehicle Telemetry Data Simulator
Generates realistic sensor data with anomalies for ML training
"""
import asyncio
import random
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import logging
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.models import Vehicle, VehicleTelemetry

logger = logging.getLogger(__name__)

class EnhancedVehicleSimulator:
    """Enhanced simulator with anomaly patterns for ML training"""
    
    def __init__(self):
        self.running = False
        self.vehicles = []
        self.vehicle_states = {}  # Track vehicle degradation states
        self.anomaly_probability = 0.15  # 15% chance of anomalous data
        
        # Failure progression patterns
        self.failure_patterns = {
            'engine_failure': {
                'progression_days': 14,
                'indicators': ['engine_temp', 'oil_pressure', 'coolant_temp'],
                'thresholds': {'engine_temp': 240, 'oil_pressure': 15, 'coolant_temp': 220}
            },
            'brake_failure': {
                'progression_days': 21,
                'indicators': ['brake_wear', 'brake_temp', 'brake_pressure'],
                'thresholds': {'brake_wear': 90, 'brake_temp': 300, 'brake_pressure': 800}
            },
            'transmission_failure': {
                'progression_days': 18,
                'indicators': ['transmission_temp', 'rpm', 'vibration_magnitude'],
                'thresholds': {'transmission_temp': 250, 'rpm': 4500, 'vibration_magnitude': 15}
            },
            'battery_failure': {
                'progression_days': 30,
                'indicators': ['battery_voltage'],
                'thresholds': {'battery_voltage': 11.5}
            }
        }
        
    async def start_simulation(self, interval_seconds: int = 30):
        """Start generating telemetry data at specified intervals"""
        self.running = True
        logger.info(f"Starting enhanced vehicle data simulation (interval: {interval_seconds}s)")
        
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
                # Initialize vehicle state if not exists
                if vehicle.id not in self.vehicle_states:
                    self.initialize_vehicle_state(vehicle.id)
                
                telemetry_data = self.generate_enhanced_telemetry(vehicle.id, current_time)
                telemetry_records.append(VehicleTelemetry(**telemetry_data))
            
            # Bulk insert telemetry data
            db.add_all(telemetry_records)
            db.commit()
            
            logger.info(f"Generated {len(telemetry_records)} telemetry records")
            
        except Exception as e:
            logger.error(f"Error generating telemetry batch: {e}")
        finally:
            db.close()
    
    def initialize_vehicle_state(self, vehicle_id: str):
        """Initialize degradation state for a vehicle"""
        self.vehicle_states[vehicle_id] = {
            'degradation_level': random.uniform(0, 0.3),  # Start with some wear
            'failure_mode': None,
            'failure_start_date': None,
            'mileage': random.randint(50000, 200000),
            'last_maintenance': datetime.utcnow() - timedelta(days=random.randint(30, 180))
        }
        
        # Randomly assign some vehicles to failure progression
        if random.random() < 0.2:  # 20% of vehicles will develop failures
            failure_type = random.choice(list(self.failure_patterns.keys()))
            self.vehicle_states[vehicle_id]['failure_mode'] = failure_type
            self.vehicle_states[vehicle_id]['failure_start_date'] = datetime.utcnow()
    
    def generate_enhanced_telemetry(self, vehicle_id: str, timestamp: datetime) -> Dict[str, Any]:
        """Generate enhanced telemetry with realistic anomalies"""
        
        vehicle_state = self.vehicle_states[vehicle_id]
        
        # Base normal values
        base_values = self.generate_normal_values()
        
        # Apply degradation and failure patterns
        if vehicle_state['failure_mode']:
            base_values = self.apply_failure_progression(base_values, vehicle_state, timestamp)
        
        # Add random anomalies
        if random.random() < self.anomaly_probability:
            base_values = self.inject_random_anomaly(base_values)
        
        # Apply realistic correlations
        base_values = self.apply_correlations(base_values)
        
        # Generate GPS coordinates
        base_lat, base_lon = 40.7128, -74.0060
        lat_offset = random.uniform(-0.1, 0.1)
        lon_offset = random.uniform(-0.1, 0.1)
        
        # Update vehicle state
        vehicle_state['mileage'] += random.uniform(0.5, 2.0)  # Add mileage
        
        return {
            'vehicle_id': vehicle_id,
            'timestamp': timestamp,
            'engine_temp': round(base_values['engine_temp'], 1),
            'oil_pressure': round(base_values['oil_pressure'], 1),
            'rpm': int(base_values['rpm']),
            'speed': round(base_values['speed'], 1),
            'fuel_level': round(base_values['fuel_level'], 1),
            'latitude': round(base_lat + lat_offset, 6),
            'longitude': round(base_lon + lon_offset, 6),
            'brake_wear': round(base_values['brake_wear'], 1),
            'tire_pressure': round(base_values['tire_pressure'], 1),
            'battery_voltage': round(base_values['battery_voltage'], 2),
            'driver_score': round(base_values['driver_score'], 1),
            'odometer': round(vehicle_state['mileage'], 1),
            'vibration_x': round(base_values['vibration_x'], 3),
            'vibration_y': round(base_values['vibration_y'], 3),
            'vibration_z': round(base_values['vibration_z'], 3),
            'coolant_temp': round(base_values['coolant_temp'], 1),
            'transmission_temp': round(base_values['transmission_temp'], 1),
            'brake_temp': round(base_values['brake_temp'], 1),
            'brake_pressure': round(base_values['brake_pressure'], 1),
            'oil_quality': round(base_values['oil_quality'], 2),
            'maintenance_required': self.determine_maintenance_required(base_values)
        }
    
    def generate_normal_values(self) -> Dict[str, float]:
        """Generate normal operating values"""
        return {
            'engine_temp': random.uniform(180, 220),
            'oil_pressure': random.uniform(30, 50),
            'rpm': random.randint(800, 3000),
            'speed': random.uniform(0, 75),
            'fuel_level': random.uniform(10, 100),
            'brake_wear': random.uniform(0, 80),
            'tire_pressure': random.uniform(28, 35),
            'battery_voltage': random.uniform(12.0, 14.5),
            'driver_score': random.uniform(70, 95),
            'vibration_x': random.uniform(-2, 2),
            'vibration_y': random.uniform(-2, 2),
            'vibration_z': random.uniform(-2, 2),
            'coolant_temp': random.uniform(160, 200),
            'transmission_temp': random.uniform(150, 200),
            'brake_temp': random.uniform(100, 200),
            'brake_pressure': random.uniform(400, 800),
            'oil_quality': random.uniform(0.7, 1.0)
        }
    
    def apply_failure_progression(self, values: Dict[str, float], vehicle_state: Dict, timestamp: datetime) -> Dict[str, float]:
        """Apply failure progression patterns"""
        
        failure_mode = vehicle_state['failure_mode']
        failure_start = vehicle_state['failure_start_date']
        
        if not failure_start:
            return values
        
        # Calculate progression (0 to 1)
        days_since_start = (timestamp - failure_start).days
        pattern = self.failure_patterns[failure_mode]
        progression = min(days_since_start / pattern['progression_days'], 1.0)
        
        # Apply degradation based on failure type
        if failure_mode == 'engine_failure':
            values['engine_temp'] += progression * 40  # Increase temp
            values['oil_pressure'] -= progression * 20  # Decrease pressure
            values['coolant_temp'] += progression * 30
            values['oil_quality'] -= progression * 0.4
            
        elif failure_mode == 'brake_failure':
            values['brake_wear'] += progression * 30
            values['brake_temp'] += progression * 150
            values['brake_pressure'] += progression * 200
            
        elif failure_mode == 'transmission_failure':
            values['transmission_temp'] += progression * 80
            values['vibration_x'] += progression * 8
            values['vibration_y'] += progression * 8
            values['rpm'] += progression * 1000  # Erratic RPM
            
        elif failure_mode == 'battery_failure':
            values['battery_voltage'] -= progression * 2.5
        
        return values
    
    def inject_random_anomaly(self, values: Dict[str, float]) -> Dict[str, float]:
        """Inject random anomalies for training data diversity"""
        
        anomaly_type = random.choice(['spike', 'drop', 'noise', 'drift'])
        sensor = random.choice(list(values.keys()))
        
        if anomaly_type == 'spike':
            values[sensor] *= random.uniform(1.5, 3.0)
        elif anomaly_type == 'drop':
            values[sensor] *= random.uniform(0.3, 0.7)
        elif anomaly_type == 'noise':
            values[sensor] += random.uniform(-10, 10)
        elif anomaly_type == 'drift':
            values[sensor] += random.uniform(-5, 5)
        
        return values
    
    def apply_correlations(self, values: Dict[str, float]) -> Dict[str, float]:
        """Apply realistic sensor correlations"""
        
        # Speed correlations
        if values['speed'] > 60:
            values['engine_temp'] += random.uniform(5, 15)
            values['rpm'] += random.randint(200, 800)
            values['fuel_level'] -= random.uniform(0.1, 0.5)
        
        # Temperature correlations
        if values['engine_temp'] > 210:
            values['oil_pressure'] -= random.uniform(2, 8)
            values['coolant_temp'] += random.uniform(5, 15)
        
        # Brake correlations
        if values['brake_wear'] > 70:
            values['brake_temp'] += random.uniform(20, 50)
        
        # Battery correlations
        if values['battery_voltage'] < 12.5:
            values['driver_score'] -= random.uniform(5, 15)
        
        return values
    
    def determine_maintenance_required(self, values: Dict[str, float]) -> bool:
        """Determine if maintenance is required based on sensor values"""
        
        critical_conditions = [
            values['engine_temp'] > 230,
            values['oil_pressure'] < 20,
            values['brake_wear'] > 85,
            values['battery_voltage'] < 11.8,
            values['coolant_temp'] > 210,
            values['transmission_temp'] > 220
        ]
        
        return any(critical_conditions)

# Global enhanced simulator instance
enhanced_simulator = EnhancedVehicleSimulator()

async def start_enhanced_data_simulation():
    """Start the enhanced background data simulation"""
    await enhanced_simulator.start_simulation(interval_seconds=30)

def stop_enhanced_data_simulation():
    """Stop the enhanced background data simulation"""
    enhanced_simulator.stop_simulation()

def set_anomaly_rate(rate: float):
    """Set the anomaly injection rate (0.0 to 1.0)"""
    enhanced_simulator.anomaly_probability = max(0.0, min(1.0, rate))
    logger.info(f"Anomaly rate set to {rate*100}%")

def trigger_vehicle_failure(vehicle_id: str, failure_type: str):
    """Manually trigger a failure progression for testing"""
    if failure_type in enhanced_simulator.failure_patterns:
        if vehicle_id not in enhanced_simulator.vehicle_states:
            enhanced_simulator.initialize_vehicle_state(vehicle_id)
        
        enhanced_simulator.vehicle_states[vehicle_id]['failure_mode'] = failure_type
        enhanced_simulator.vehicle_states[vehicle_id]['failure_start_date'] = datetime.utcnow()
        logger.info(f"Triggered {failure_type} for vehicle {vehicle_id}")
    else:
        logger.error(f"Unknown failure type: {failure_type}")