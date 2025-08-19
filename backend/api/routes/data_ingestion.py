"""Data ingestion and telemetry endpoints"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Dict, List, Any
from datetime import datetime, timedelta

from backend.database.connection import get_db
from backend.database.models import VehicleTelemetry, Vehicle

router = APIRouter()

@router.get("/telemetry")
async def get_telemetry_stats(db: Session = Depends(get_db)) -> Dict[str, Any]:
    """Get telemetry data statistics"""
    
    # Get total count
    total_records = db.query(VehicleTelemetry).count()
    
    # Get recent data (last 24 hours)
    cutoff_time = datetime.utcnow() - timedelta(hours=24)
    recent_count = db.query(VehicleTelemetry).filter(
        VehicleTelemetry.timestamp >= cutoff_time
    ).count()
    
    # Get recent samples
    recent_data = db.query(VehicleTelemetry).order_by(
        VehicleTelemetry.timestamp.desc()
    ).limit(5).all()
    
    # Convert to dict
    recent_samples = []
    for record in recent_data:
        recent_samples.append({
            'vehicle_id': record.vehicle_id,
            'timestamp': record.timestamp.isoformat(),
            'engine_temp': record.engine_temp,
            'oil_pressure': record.oil_pressure,
            'brake_wear': record.brake_wear,
            'vibration_x': record.vibration_x,
            'battery_voltage': record.battery_voltage,
            'maintenance_required': record.maintenance_required
        })
    
    return {
        'total_records': total_records,
        'recent_records_24h': recent_count,
        'recent_data': recent_samples,
        'last_updated': datetime.utcnow().isoformat()
    }

@router.post("/set-anomaly-rate")
async def set_anomaly_rate(data: Dict[str, float]) -> Dict[str, Any]:
    """Set the anomaly rate for data simulation"""
    rate = data.get('rate', 0.2)
    
    # Import and set the rate
    try:
        from backend.services.enhanced_data_simulator import set_anomaly_rate
        set_anomaly_rate(rate)
        return {
            'message': f'Anomaly rate set to {rate*100}%',
            'rate': rate
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/trigger-failure")
async def trigger_failure(data: Dict[str, str]) -> Dict[str, Any]:
    """Trigger a specific failure pattern for testing"""
    vehicle_id = data.get('vehicle_id')
    failure_type = data.get('failure_type')
    
    if not vehicle_id or not failure_type:
        raise HTTPException(status_code=400, detail="vehicle_id and failure_type required")
    
    try:
        from backend.services.enhanced_data_simulator import trigger_vehicle_failure
        trigger_vehicle_failure(vehicle_id, failure_type)
        return {
            'message': f'Triggered {failure_type} for vehicle {vehicle_id}',
            'vehicle_id': vehicle_id,
            'failure_type': failure_type
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))