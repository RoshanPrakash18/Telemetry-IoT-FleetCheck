from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/")
async def get_dashboard():
    return {
        "totalVehicles": 247,
        "activeVehicles": 231,
        "criticalAlerts": 3,
        "predictionsToday": 12,
        "systemHealth": "Operational",
        "telemetryData": [
            {"time": "00:00", "temperature": 65, "pressure": 30, "rpm": 1200},
            {"time": "04:00", "temperature": 68, "pressure": 32, "rpm": 1350},
            {"time": "08:00", "temperature": 72, "pressure": 35, "rpm": 1500},
            {"time": "12:00", "temperature": 75, "pressure": 38, "rpm": 1650},
            {"time": "16:00", "temperature": 73, "pressure": 36, "rpm": 1400},
            {"time": "20:00", "temperature": 70, "pressure": 33, "rpm": 1250}
        ],
        "lastUpdated": datetime.now().isoformat()
    }
