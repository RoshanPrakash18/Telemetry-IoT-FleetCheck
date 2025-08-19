"""
Database models for the Fleet Predictive Maintenance Platform
"""
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

Base = declarative_base()

class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    license_plate = Column(String, unique=True, nullable=False)
    make = Column(String, nullable=False)
    model = Column(String, nullable=False)
    year = Column(Integer, nullable=False)
    vehicle_type = Column(String, default="truck")
    status = Column(String, default="active")
    created_at = Column(DateTime, default=datetime.utcnow)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_service_date = Column(DateTime)
    
    # Relationships
    telemetry_data = relationship("VehicleTelemetry", back_populates="vehicle")

class VehicleTelemetry(Base):
    __tablename__ = "vehicle_telemetry"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(String, ForeignKey("vehicles.id"), nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    
    # Enhanced sensor data
    engine_temp = Column(Float)  # Engine temperature (°F)
    oil_pressure = Column(Float)  # Oil pressure (PSI)
    rpm = Column(Integer)  # Engine RPM
    speed = Column(Float)  # Vehicle speed (mph)
    fuel_level = Column(Float)  # Fuel level (%)
    latitude = Column(Float)  # GPS latitude
    longitude = Column(Float)  # GPS longitude
    
    # Additional predictive maintenance sensors
    brake_wear = Column(Float)  # Brake pad wear (%)
    tire_pressure = Column(Float)  # Tire pressure (PSI)
    battery_voltage = Column(Float)  # Battery voltage (V)
    coolant_temp = Column(Float)  # Coolant temperature (°F)
    transmission_temp = Column(Float)  # Transmission temperature (°F)
    vibration_x = Column(Float)  # Vibration X-axis (g)
    vibration_y = Column(Float)  # Vibration Y-axis (g)
    vibration_z = Column(Float)  # Vibration Z-axis (g)
    air_filter_pressure = Column(Float)  # Air filter pressure drop (inH2O)
    exhaust_temp = Column(Float)  # Exhaust temperature (°F)
    
    # Maintenance flags
    maintenance_required = Column(Boolean, default=False)
    driver_score = Column(Float)  # Driver behavior score (0-100)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="telemetry_data")

class MLModel(Base):
    __tablename__ = "ml_models"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    model_type = Column(String, nullable=False)  # engine_failure, brake_failure, etc.
    version = Column(String, nullable=False)
    accuracy = Column(Float)
    status = Column(String, default="not_trained")  # not_trained, training, active, inactive
    training_samples = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    last_trained = Column(DateTime)
    model_path = Column(String)  # Path to saved model file
    hyperparameters = Column(Text)  # JSON string of hyperparameters
    
class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(String, ForeignKey("vehicles.id"), nullable=False)
    alert_type = Column(String, nullable=False)  # maintenance, failure, warning
    severity = Column(String, nullable=False)  # low, medium, high, critical
    message = Column(Text, nullable=False)
    component = Column(String)  # engine, brakes, transmission, etc.
    predicted_failure_date = Column(DateTime)
    confidence = Column(Float)
    acknowledged = Column(Boolean, default=False)
    resolved = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)
    
    # Relationships
    vehicle = relationship("Vehicle")

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    vehicle_id = Column(String, ForeignKey("vehicles.id"), nullable=False)
    maintenance_type = Column(String, nullable=False)  # scheduled, unscheduled, emergency
    component = Column(String)  # engine, brakes, transmission, etc.
    description = Column(Text)
    cost = Column(Float)
    labor_hours = Column(Float)
    parts_replaced = Column(Text)  # JSON string of parts
    performed_by = Column(String)
    scheduled_date = Column(DateTime)
    completed_date = Column(DateTime)
    next_service_date = Column(DateTime)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    vehicle = relationship("Vehicle")