from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks, Request
from sqlalchemy.orm import Session
from typing import Dict, List, Any
from datetime import datetime

from backend.database.connection import get_db
from backend.services.prediction_service import PredictionService
from backend.ml.model_registry import ModelRegistry
from backend.api.dependencies.ml_dependencies import get_model_registry

router = APIRouter(prefix="/api/predictions", tags=["predictions"])

@router.post("/generate/{vehicle_id}")
async def generate_predictions(
    vehicle_id: str,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    model_registry: ModelRegistry = Depends(get_model_registry)
) -> Dict[str, Any]:
    """Generate predictions for a specific vehicle"""
    try:
        service = PredictionService(db, model_registry)
        predictions = service.generate_predictions(vehicle_id)
        return {
            "vehicle_id": vehicle_id,
            "predictions": predictions,
            "generated_at": datetime.utcnow().isoformat()
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating predictions: {str(e)}")

@router.get("/vehicle/{vehicle_id}")
async def get_vehicle_predictions(
    vehicle_id: str,
    days_back: int = 30,
    db: Session = Depends(get_db),
    model_registry: ModelRegistry = Depends(get_model_registry)
) -> Dict[str, Any]:
    """Get historical predictions for a vehicle"""
    try:
        service = PredictionService(db, model_registry)
        predictions = service.get_vehicle_predictions(vehicle_id, days_back)
        return {
            "vehicle_id": vehicle_id,
            "predictions": predictions,
            "count": len(predictions)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/generate-all")
async def generate_all_predictions(
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    model_registry: ModelRegistry = Depends(get_model_registry)
) -> Dict[str, Any]:
    """Generate predictions for all active vehicles"""
    def run_predictions():
        service = PredictionService(db, model_registry)
        return service.generate_all_predictions()
    
    background_tasks.add_task(run_predictions)
    
    return {
        "message": "Prediction generation started for all vehicles",
        "started_at": datetime.utcnow().isoformat()
    }

@router.get("/health")
async def health_check() -> Dict[str, str]:
    """Health check endpoint for predictions service"""
    return {
        "status": "healthy",
        "service": "predictions",
        "timestamp": datetime.utcnow().isoformat()
    }
