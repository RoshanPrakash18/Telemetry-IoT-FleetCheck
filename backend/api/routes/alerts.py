from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/")
async def get_alerts():
    return [
        {
            "id": 1,
            "vehicleId": "FL-004",
            "severity": "critical",
            "title": "Battery Voltage Critical",
            "message": "Battery voltage has dropped below safe operating levels",
            "timestamp": "2025-08-18T10:30:00Z",
            "status": "active",
            "component": "Battery System"
        },
        {
            "id": 2,
            "vehicleId": "FL-001",
            "severity": "high",
            "title": "Engine Temperature High",
            "message": "Engine temperature exceeding normal operating range",
            "timestamp": "2025-08-18T09:15:00Z",
            "status": "active",
            "component": "Engine"
        },
        {
            "id": 3,
            "vehicleId": "FL-002",
            "severity": "medium",
            "title": "Brake Wear Warning",
            "message": "Brake pads showing signs of wear, schedule maintenance",
            "timestamp": "2025-08-18T08:45:00Z",
            "status": "acknowledged",
            "component": "Brake System"
        }
    ]
