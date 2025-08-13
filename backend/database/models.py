"""
Database models for fleet predictive maintenance platform
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Index
from sqlalchemy.orm import relationship
from datetime import datetime
from .connection import Base

class Vehicle(Base):
    __tablename__ = "vehicles"
    
    id = Column(String(50), primary_key=True, index=True)
    license_plate = Column(String(20), unique=True, nullable=False, index=True)
    make = Column(String(50), nullable=False)
    model = Column(String(50), nullable=False)
    year = Column(Integer, nullable=False)
    vehicle_type = Column(String(20), default="truck")
    status = Column(String(20), default="active")
    last_service_date = Column(DateTime)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    telemetry = relationship("VehicleTelemetry", back_populates="vehicle")
    predictions = relationship("Prediction", back_populates="vehicle")
    alerts = relationship("Alert", back_populates="vehicle")
    maintenance_records = relationship("MaintenanceRecord", back_populates="vehicle")

class VehicleTelemetry(Base):
    __tablename__ = "vehicle_telemetry"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=False, index=True)
    timestamp = Column(DateTime, nullable=False, index=True)
    
    # Engine metrics
    engine_temp = Column(Float)
    oil_pressure = Column(Float)
    rpm = Column(Integer)
    
    # Performance metrics
    speed = Column(Float)
    fuel_level = Column(Float)
    odometer = Column(Float)
    
    # Location data
    latitude = Column(Float)
    longitude = Column(Float)
    
    # Wear indicators
    brake_wear = Column(Float)
    tire_pressure = Column(Float)
    battery_voltage = Column(Float)
    
    # Diagnostic codes
    dtc_codes = Column(Text)
    driver_score = Column(Float)
    
    # Maintenance flags
    maintenance_required = Column(Boolean, default=False)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_vehicle_timestamp', 'vehicle_id', 'timestamp'),
    )
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="telemetry")

class Prediction(Base):
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Prediction details
    prediction_type = Column(String(50), nullable=False)  # 'failure', 'maintenance', 'anomaly'
    prediction_date = Column(DateTime, nullable=False)
    confidence_score = Column(Float, nullable=False)
    
    # Component predictions
    engine_failure_risk = Column(Float)
    transmission_failure_risk = Column(Float)
    brake_failure_risk = Column(Float)
    battery_failure_risk = Column(Float)
    
    # Maintenance recommendations
    recommended_action = Column(Text)
    estimated_cost = Column(Float)
    urgency_level = Column(String(20))  # 'low', 'medium', 'high', 'critical'
    
    # Model information
    model_version = Column(String(20))
    model_features = Column(Text)
    
    # Status tracking
    status = Column(String(20), default="active")  # 'active', 'resolved', 'dismissed'
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="predictions")

class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=False, index=True)
    prediction_id = Column(Integer, ForeignKey("predictions.id"), index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Alert details
    alert_type = Column(String(50), nullable=False)  # 'maintenance', 'failure', 'anomaly'
    severity = Column(String(20), nullable=False)  # 'low', 'medium', 'high', 'critical'
    title = Column(String(200), nullable=False)
    description = Column(Text)
    
    # Status tracking
    status = Column(String(20), default="new")  # 'new', 'acknowledged', 'resolved'
    acknowledged_by = Column(String(100))
    acknowledged_at = Column(DateTime)
    resolved_at = Column(DateTime)
    
    # Notification tracking
    email_sent = Column(Boolean, default=False)
    sms_sent = Column(Boolean, default=False)
    push_notification_sent = Column(Boolean, default=False)
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="alerts")
    prediction = relationship("Prediction")

class MaintenanceRecord(Base):
    __tablename__ = "maintenance_records"
    
    id = Column(Integer, primary_key=True, index=True)
    vehicle_id = Column(String(50), ForeignKey("vehicles.id"), nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)
    
    # Maintenance details
    maintenance_type = Column(String(50), nullable=False)
    description = Column(Text)
    cost = Column(Float)
    mileage = Column(Float)
    service_location = Column(String(200))
    
    # Parts replaced
    parts_replaced = Column(Text)
    labor_hours = Column(Float)
    
    # Technician information
    technician_name = Column(String(100))
    technician_notes = Column(Text)
    
    # Status
    status = Column(String(20), default="completed")  # 'scheduled', 'in_progress', 'completed'
    
    # Relationships
    vehicle = relationship("Vehicle", back_populates="maintenance_records")

class FleetMetrics(Base):
    __tablename__ = "fleet_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    date = Column(DateTime, nullable=False, index=True)
    
    # Fleet-wide metrics
    total_vehicles = Column(Integer)
    active_vehicles = Column(Integer)
    maintenance_required = Column(Integer)
    critical_alerts = Column(Integer)
    
    # Performance metrics
    average_oee = Column(Float)
    average_utilization = Column(Float)
    fuel_efficiency = Column(Float)
    
    # Cost metrics
    total_maintenance_cost = Column(Float)
    unplanned_maintenance_cost = Column(Float)
    downtime_hours = Column(Float)
    
    # Prediction metrics
    prediction_accuracy = Column(Float)
    false_positive_rate = Column(Float)
    false_negative_rate = Column(Float)
    
    # Indexes for performance
    __table_args__ = (
        Index('idx_date', 'date'),
    )
