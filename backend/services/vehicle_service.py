from sqlalchemy.orm import Session
from ..database.models import Vehicle, VehicleTelemetry
from datetime import datetime, timedelta

class VehicleService:
    def __init__(self, db: Session):
        self.db = db

    def get_vehicle_health(self, vehicle_id: str):
        """Get comprehensive health metrics for a vehicle"""
        telemetry = self.db.query(VehicleTelemetry).filter(
            VehicleTelemetry.vehicle_id == vehicle_id
        ).order_by(VehicleTelemetry.timestamp.desc()).first()

        if not telemetry:
            return {"error": "No telemetry data available for this vehicle"}

        health_metrics = {
            "engine_temp": telemetry.engine_temp,
            "oil_pressure": telemetry.oil_pressure,
            "rpm": telemetry.rpm,
            "speed": telemetry.speed,
            "fuel_level": telemetry.fuel_level,
            "battery_voltage": telemetry.battery_voltage,
            "maintenance_required": telemetry.maintenance_required,
        }

        return health_metrics

    def get_maintenance_schedule(self, vehicle_id: str):
        """Predict maintenance schedule for a vehicle"""
        vehicle = self.db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()

        if not vehicle:
            return {"error": "Vehicle not found"}

        # Example logic for maintenance prediction
        last_service_date = vehicle.last_service_date or datetime.utcnow() - timedelta(days=180)
        next_service_due = last_service_date + timedelta(days=180)

        return {
            "last_service_date": last_service_date.isoformat(),
            "next_service_due": next_service_due.isoformat(),
        }

    def get_fleet_summary(self):
        """Get fleet-wide summary statistics"""
        total_vehicles = self.db.query(Vehicle).count()
        active_vehicles = self.db.query(Vehicle).filter(Vehicle.status == "active").count()
        inactive_vehicles = total_vehicles - active_vehicles

        return {
            "total_vehicles": total_vehicles,
            "active_vehicles": active_vehicles,
            "inactive_vehicles": inactive_vehicles,
        }
