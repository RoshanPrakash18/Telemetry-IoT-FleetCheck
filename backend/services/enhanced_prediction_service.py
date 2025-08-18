"""Enhanced prediction service with comprehensive error handling and validation"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any, Tuple
from datetime import datetime, timedelta
import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
import json
from pydantic import BaseModel, validator
import asyncio
from concurrent.futures import ThreadPoolExecutor
from fastapi import HTTPException

from backend.database.models import Vehicle, VehicleTelemetry, Prediction, Alert
from backend.ml.features import FeatureEngineer
from backend.ml.model_registry import ModelRegistry
from config.ml_config import MLConfig

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom validation error"""
    pass

class PredictionService:
    """Enhanced service for generating predictive maintenance predictions with comprehensive validation"""
    
    def __init__(self, db: Session, model_registry: ModelRegistry):
        self.db = db
        self.model_registry = model_registry
        self.feature_engineer = FeatureEngineer()
        self.config = MLConfig()
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def generate_prediction(self, vehicle_id: str) -> Dict[str, Any]:
        """Generate prediction for a single vehicle with comprehensive validation"""
        try:
            # Validate vehicle
            vehicle = await self._validate_vehicle(vehicle_id)
            
            # Get and validate telemetry data
            telemetry_data = await self._get_telemetry_data(vehicle_id)
            if not telemetry_data:
                raise ValidationError(f"No telemetry data found for vehicle {vehicle_id}")
            
            # Validate data quality
            await self._validate_telemetry_quality(telemetry_data)
            
            # Generate features
            features = await self._create_features_async(telemetry_data)
            
            # Generate predictions
            predictions = await self._generate_component_predictions(vehicle_id, features)
            
            # Store predictions
            stored_predictions = await self._store_predictions(vehicle_id, predictions)
            
            # Create alerts for high-risk predictions
            await self._create_alerts_async(vehicle_id, predictions)
            
            return {
                "vehicle_id": vehicle_id,
                "predictions": predictions,
                "timestamp": datetime.utcnow().isoformat(),
                "status": "success"
            }
            
        except ValidationError as e:
            logger.error(f"Validation error for vehicle {vehicle_id}: {e}")
            raise HTTPException(status_code=400, detail=str(e))
        except Exception as e:
            logger.error(f"Error generating prediction for vehicle {vehicle_id}: {e}")
            raise HTTPException(status_code=500, detail="Internal server error")
    
    async def generate_batch_predictions(self, vehicle_ids: List[str]) -> Dict[str, Any]:
        """Generate predictions for multiple vehicles with batch processing"""
        try:
            # Validate request
            if not vehicle_ids:
                raise ValidationError("No vehicle IDs provided")
            
            # Get active vehicles
            vehicles = await self._get_active_vehicles(vehicle_ids)
            
            # Process in parallel
            tasks = [self.generate_prediction(vehicle.id) for vehicle in vehicles]
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            successful = []
            failed = []
            
            for vehicle_id, result in zip([v.id for v in vehicles], results):
                if isinstance(result, Exception):
                    failed.append({
                        "vehicle_id": vehicle_id,
                        "error": str(result)
                    })
                else:
                    successful.append(result)
            
            return {
                "total_vehicles": len(vehicles),
                "successful": len(successful),
                "failed": len(failed),
                "results": successful,
                "errors": failed,
                "timestamp": datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error in batch prediction: {e}")
            raise HTTPException(status_code=500, detail="Batch prediction failed")
    
    async def _validate_vehicle(self, vehicle_id: str) -> Vehicle:
        """Validate vehicle exists and is active"""
        vehicle = self.db.query(Vehicle).filter(
            Vehicle.id == vehicle_id,
            Vehicle.status == 'active'
        ).first()
        
        if not vehicle:
            raise ValidationError(f"Vehicle {vehicle_id} not found or inactive")
        
        return vehicle
    
    async def _get_telemetry_data(self, vehicle_id: str) -> List[VehicleTelemetry]:
        """Get validated telemetry data for vehicle"""
        cutoff_date = datetime.utcnow() - timedelta(days=self.config.TELEMETRY_LOOKBACK_DAYS)
        
        telemetry_data = self.db.query(VehicleTelemetry).filter(
            and_(
                VehicleTelemetry.vehicle_id == vehicle_id,
                VehicleTelemetry.timestamp >= cutoff_date
            )
        ).order_by(VehicleTelemetry.timestamp.asc()).all()
        
        return telemetry_data
    
    async def _validate_telemetry_quality(self, telemetry_data: List[VehicleTelemetry]) -> None:
        """Validate telemetry data quality"""
        if len(telemetry_data) < self.config.MIN_TELEMETRY_POINTS:
            raise ValidationError(
                f"Insufficient telemetry data. Required: {self.config.MIN_TELEMETRY_POINTS}, "
                f"Found: {len(telemetry_data)}"
            )
        
        # Check for missing critical sensors
        df = pd.DataFrame([{
            'engine_temp': t.engine_temp,
            'oil_pressure': t.oil_pressure,
            'rpm': t.rpm,
            'speed': t.speed,
            'brake_wear': t.brake_wear,
            'battery_voltage': t.battery_voltage
        } for t in telemetry_data])
        
        missing_sensors = []
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed']:
            if df[col].isnull().sum() > len(df) * 0.1:  # More than 10% missing
                missing_sensors.append(col)
        
        if missing_sensors:
            raise ValidationError(f"Critical sensors missing data: {missing_sensors}")
    
    async def _create_features_async(self, telemetry_data: List[VehicleTelemetry]) -> pd.DataFrame:
        """Create features asynchronously"""
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(
            self.executor,
            self._create_features_sync,
            telemetry_data
        )
    
    def _create_features_sync(self, telemetry_data: List[VehicleTelemetry]) -> pd.DataFrame:
        """Create features from telemetry data synchronously"""
        df = pd.DataFrame([{
            'timestamp': t.timestamp,
            'engine_temp': t.engine_temp,
            'oil_pressure': t.oil_pressure,
            'rpm': t.rpm,
            'speed': t.speed,
            'brake_wear': t.brake_wear,
            'battery_voltage': t.battery_voltage,
            'fuel_level': t.fuel_level,
            'tire_pressure': t.tire_pressure,
            'mileage': t.mileage
        } for t in telemetry_data])
        
        return self.feature_engineer.create_features(df)
    
    async def _generate_component_predictions(self, vehicle_id: str, features: pd.DataFrame) -> Dict[str, Any]:
        """Generate predictions for all components"""
        predictions = {}
        
        # Get latest model for each component
        components = ['engine', 'transmission', 'brakes', 'battery']
        
        for component in components:
            try:
                model = self.model_registry.get_latest_model(component)
                if not model:
                    logger.warning(f"No model found for component: {component}")
                    continue
                
                # Prepare features for prediction
                feature_vector = self._prepare_features_for_model(features, component)
                
                # Generate prediction
                prediction = model.predict(feature_vector)[0]
                probability = model.predict_proba(feature_vector)[0] if hasattr(model, 'predict_proba') else None
                
                # Calculate risk score
                risk_score = self._calculate_risk_score(prediction, probability)
                
                predictions[component] = {
                    "failure_probability": float(prediction) if probability is None else float(probability[1]),
                    "risk_score": risk_score,
                    "predicted_failure_date": self._estimate_failure_date(features, prediction),
                    "confidence": self._calculate_confidence(features, component)
                }
                
            except Exception as e:
                logger.error(f"Error generating prediction for {component}: {e}")
                predictions[component] = {
                    "error": str(e),
                    "failure_probability": None,
                    "risk_score": None,
                    "predicted_failure_date": None,
                    "confidence": 0.0
                }
        
        return predictions
    
    def _prepare_features_for_model(self, features: pd.DataFrame, component: str) -> np.ndarray:
        """Prepare features for specific component model"""
        # Select relevant features based on component
        if component == 'engine':
            feature_cols = ['engine_temp_mean', 'oil_pressure_mean', 'rpm_mean', 'engine_temp_std']
        elif component == 'transmission':
            feature_cols = ['rpm_mean', 'speed_mean', 'rpm_std', 'speed_std']
        elif component == 'brakes':
            feature_cols = ['brake_wear_mean', 'speed_mean', 'brake_wear_trend']
        elif component == 'battery':
            feature_cols = ['battery_voltage_mean', 'battery_voltage_std', 'battery_voltage_trend']
        else:
            feature_cols = features.columns.tolist()
        
        # Ensure all required features exist
        available_features = [col for col in feature_cols if col in features.columns]
        feature_vector = features[available_features].iloc[-1:].values
        
        return feature_vector
    
    def _calculate_risk_score(self, prediction: float, probability: Optional[np.ndarray]) -> float:
        """Calculate risk score based on prediction and probability"""
        if probability is not None:
            # Use probability of failure (class 1)
            risk = float(probability[1]) if len(probability) > 1 else float(prediction)
        else:
            risk = float(prediction)
        
        # Scale to 0-100
        return min(100, max(0, risk * 100))
    
    def _estimate_failure_date(self, features: pd.DataFrame, prediction: float) -> Optional[str]:
        """Estimate failure date based on current condition and prediction"""
        if prediction < 0.3:  # Low risk
            return None
        
        # Simple estimation based on current mileage and degradation rate
        current_mileage = features['mileage'].iloc[-1]
        degradation_rate = prediction
        
        # Estimate days until failure (simplified)
        days_until_failure = max(1, int((1 - degradation_rate) * 365))
        failure_date = datetime.utcnow() + timedelta(days=days_until_failure)
        
        return failure_date.isoformat()
    
    def _calculate_confidence(self, features: pd.DataFrame, component: str) -> float:
        """Calculate prediction confidence based on data quality and quantity"""
        # Base confidence on data completeness and recency
        completeness = 1 - (features.isnull().sum().sum() / (len(features) * len(features.columns)))
        recency = min(1.0, len(features) / self.config.MIN_TELEMETRY_POINTS)
        
        return min(1.0, completeness * recency * 0.9)  # Cap at 90%
    
    async def _store_predictions(self, vehicle_id: str, predictions: Dict[str, Any]) -> List[Prediction]:
        """Store predictions in database"""
        stored_predictions = []
        
        for component, pred_data in predictions.items():
            if "error" in pred_data:
                continue
            
            prediction = Prediction(
                vehicle_id=vehicle_id,
                component=component,
                failure_probability=pred_data["failure_probability"],
                risk_score=pred_data["risk_score"],
                predicted_failure_date=pred_data["predicted_failure_date"],
                confidence=pred_data["confidence"],
                created_at=datetime.utcnow()
            )
            
            self.db.add(prediction)
            stored_predictions.append(prediction)
        
        self.db.commit()
        return stored_predictions
    
    async def _create_alerts_async(self, vehicle_id: str, predictions: Dict[str, Any]) -> None:
        """Create alerts for high-risk predictions asynchronously"""
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            self.executor,
            self._create_alerts_sync,
            vehicle_id,
            predictions
        )
    
    def _create_alerts_sync(self, vehicle_id: str, predictions: Dict[str, Any]) -> None:
        """Create alerts for high-risk predictions synchronously"""
        for component, pred_data in predictions.items():
            if "error" in pred_data:
                continue
            
            if pred_data["risk_score"] >= self.config.ALERT_THRESHOLD:
                # Check if alert already exists for this component
                existing_alert = self.db.query(Alert).filter(
                    and_(
                        Alert.vehicle_id == vehicle_id,
                        Alert.component == component,
                        Alert.status.in_(['active', 'pending'])
                    )
                ).first()
                
                if not existing_alert:
                    alert = Alert(
                        vehicle_id=vehicle_id,
                        component=component,
                        alert_type='maintenance_required',
                        severity='high' if pred_data["risk_score"] > 80 else 'medium',
                        message=f"High failure probability detected for {component}",
                        risk_score=pred_data["risk_score"],
                        created_at=datetime.utcnow()
                    )
                    
                    self.db.add(alert)
        
        self.db.commit()
    
    async def _get_active_vehicles(self, vehicle_ids: List[str]) -> List[Vehicle]:
        """Get active vehicles from provided IDs"""
        vehicles = self.db.query(Vehicle).filter(
            Vehicle.id.in_(vehicle_ids),
            Vehicle.status == 'active'
        ).all()
        
        return vehicles
    
    async def get_prediction_history(self, vehicle_id: str, days: int = 30) -> Dict[str, Any]:
        """Get prediction history for a vehicle"""
        try:
            cutoff_date = datetime.utcnow() - timedelta(days=days)
            
            predictions = self.db.query(Prediction).filter(
                and_(
                    Prediction.vehicle_id == vehicle_id,
                    Prediction.created_at >= cutoff_date
                )
            ).order_by(Prediction.created_at.desc()).all()
            
            return {
                "vehicle_id": vehicle_id,
                "predictions": [
                    {
                        "component": p.component,
                        "failure_probability": p.failure_probability,
                        "risk_score": p.risk_score,
                        "predicted_failure_date": p.predicted_failure_date.isoformat() if p.predicted_failure_date else None,
                        "confidence": p.confidence,
                        "created_at": p.created_at.isoformat()
                    }
                    for p in predictions
                ],
                "count": len(predictions)
            }
            
        except Exception as e:
            logger.error(f"Error getting prediction history: {e}")
            raise HTTPException(status_code=500, detail="Failed to retrieve prediction history")
