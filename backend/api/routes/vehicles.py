"""
Vehicle management endpoints for fleet operations
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime, timedelta

from ...database.connection import get_db
from ...database.models import Vehicle, VehicleTelemetry
from ...services.vehicle_service import VehicleService

router = APIRouter()

# Pydantic models
class VehicleResponse(BaseModel):
    id: str
    license_plate: str
    make: str
    model: str
    year: int
    vehicle_type: str
    status: str
    last_updated: datetime
    
    class Config:
        from_attributes = True

class VehicleTelemetryResponse(BaseModel):
    id: int
    vehicle_id: str
    timestamp: datetime
    engine_temp: float
    oil_pressure: float
    rpm: int
    speed: float
    fuel_level: float
    latitude: float
    longitude: float
    brake_wear: float
    tire_pressure: float
    battery_voltage: float
    maintenance_required: bool
    
    class Config:
        from_attributes = True

class VehicleCreate(BaseModel):
    license_plate: str
    make: str
    model: str
    year: int
    vehicle_type: str = "truck"

class VehicleUpdate(BaseModel):
    status: Optional[str] = None
    last_service_date: Optional[datetime] = None

@router.get("/")
async def get_vehicles(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[str] = None,
    vehicle_type: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all vehicles from database"""
    vehicles = db.query(Vehicle).offset(skip).limit(limit).all()
    return [{
        "id": v.id,
        "name": f"{v.make} {v.model}",
        "make": v.make,
        "model": v.model,
        "license_plate": v.license_plate,
        "status": v.status,
        "year": v.year
    } for v in vehicles]

@router.get("/{vehicle_id}", response_model=VehicleResponse)
async def get_vehicle(vehicle_id: str, db: Session = Depends(get_db)):
    """Get specific vehicle by ID"""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    return vehicle

@router.post("/", response_model=VehicleResponse)
async def create_vehicle(vehicle: VehicleCreate, db: Session = Depends(get_db)):
    """Create a new vehicle"""
    # Generate ID from license plate if not provided
    vehicle_data = vehicle.dict()
    vehicle_data['id'] = vehicle.license_plate
    
    db_vehicle = Vehicle(**vehicle_data)
    db.add(db_vehicle)
    db.commit()
    db.refresh(db_vehicle)
    return db_vehicle

@router.put("/{vehicle_id}", response_model=VehicleResponse)
async def update_vehicle(
    vehicle_id: str, 
    vehicle_update: VehicleUpdate, 
    db: Session = Depends(get_db)
):
    """Update vehicle information"""
    vehicle = db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
    if not vehicle:
        raise HTTPException(status_code=404, detail="Vehicle not found")
    
    update_data = vehicle_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(vehicle, field, value)
    
    db.commit()
    db.refresh(vehicle)
    return vehicle

@router.get("/{vehicle_id}/telemetry", response_model=List[VehicleTelemetryResponse])
async def get_vehicle_telemetry(
    vehicle_id: str,
    hours: int = Query(24, ge=1, le=168),
    db: Session = Depends(get_db)
):
    """Get telemetry data for a specific vehicle"""
    cutoff_time = datetime.utcnow() - timedelta(hours=hours)
    
    telemetry = db.query(VehicleTelemetry).filter(
        VehicleTelemetry.vehicle_id == vehicle_id,
        VehicleTelemetry.timestamp >= cutoff_time
    ).order_by(VehicleTelemetry.timestamp.desc()).all()
    
    return telemetry

@router.get("/{vehicle_id}/health")
async def get_vehicle_health(vehicle_id: str, db: Session = Depends(get_db)):
    """Get comprehensive health metrics for a vehicle"""
    service = VehicleService(db)
    health_metrics = service.get_vehicle_health(vehicle_id)
    return health_metrics

@router.get("/{vehicle_id}/maintenance-schedule")
async def get_maintenance_schedule(vehicle_id: str, db: Session = Depends(get_db)):
    """Get predicted maintenance schedule for a vehicle"""
    service = VehicleService(db)
    schedule = service.get_maintenance_schedule(vehicle_id)
    return schedule

@router.get("/fleet-summary")
async def get_fleet_summary(db: Session = Depends(get_db)):
    """Get fleet-wide summary statistics"""
    service = VehicleService(db)
    summary = service.get_fleet_summary()
    return summary
