"""Prediction service for generating maintenance predictions"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
import logging
from sqlalchemy.orm import Session
from sqlalchemy import and_

from backend.database.models import Vehicle, VehicleTelemetry, Prediction, Alert
from backend.ml.features import FeatureEngineer
from backend.ml.model_registry import ModelRegistry
from config.ml_config import MLConfig

logger = logging.getLogger(__name__)

class PredictionService:
    """Service for generating predictive maintenance predictions"""
    
    def __init__(self, db: Session, model_registry: ModelRegistry):
        self.db = db
        self.model_registry = model_registry
        self.feature_engineer = FeatureEngineer()
        self.config = MLConfig()
    
    def generate_predictions(self, vehicle_id: str) -> Dict[str, Any]:
        """Generate predictions for a specific vehicle"""
        
        # Get vehicle data
        vehicle = self.db.query(Vehicle).filter(Vehicle.id == vehicle_id).first()
        if not vehicle:
            raise ValueError(f"Vehicle {vehicle_id} not found")
        
        # Get recent telemetry data
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        telemetry_data = self.db.query(VehicleTelemetry).filter(
            and_(
                VehicleTelemetry.vehicle_id == vehicle_id,
                VehicleTelemetry.timestamp >= cutoff_date
            )
        ).all()
        
        if not telemetry_data:
            logger.warning(f"No telemetry data found for vehicle {vehicle_id}")
            return {}
        
        # Convert to DataFrame
        df = pd.DataFrame([{
            'vehicle_id': t.vehicle_id,
            'timestamp': t.timestamp,
            'engine_temp': t.engine_temp,
            'oil_pressure': t.oil_pressure,
            'rpm': t.rpm,
            'speed': t.speed,
            'fuel_level': t.fuel_level,
            'odometer': t.odometer,
            'brake_wear': t.brake_wear,
            'tire_pressure': t.tire_pressure,
            'battery_voltage': t.battery_voltage,
            'driver_score': t.driver_score
        } for t in telemetry_data])
        
        # Create features
        features = self.feature_engineer.create_features(df)
        
        # Get latest features
        latest_features = features.iloc[-1:].copy()
        
        # Generate predictions
        predictions = {}
        component_models = ['engine_failure', 'transmission_failure', 
                          'brake_failure', 'battery_failure']
        
        for component in component_models:
            model = self.model_registry.get_model(component)
            if model is None:
                logger.warning(f"No model found for {component}")
                continue
            
            # Get feature names for this model
            model_info = self.model_registry.get_model_info(component)
            feature_names = model_info.get('features', [])
            
            # Prepare features
            X = latest_features[feature_names].fillna(0)
            
            # Make prediction
            try:
                probability = model.predict_proba(X)[0][1]
                risk_level = self._get_risk_level(probability)
                
                prediction = Prediction(
                    vehicle_id=vehicle_id,
                    component=component,
                    probability=probability,
                    risk_level=risk_level,
                    predicted_date=datetime.utcnow(),
                    features=X.iloc[0].to_dict()
                )
                
                self.db.add(prediction)
                predictions[component] = {
                    'probability': probability,
                    'risk_level': risk_level,
                    'predicted_date': prediction.predicted_date
                }
                
                # Create alert if high risk
                if risk_level in ['high', 'critical']:
                    self._create_alert(vehicle_id, component, probability, risk_level)
                
            except Exception as e:
                logger.error(f"Error generating prediction for {component}: {e}")
        
        self.db.commit()
        return predictions
    
    def generate_all_predictions(self) -> Dict[str, Any]:
        """Generate predictions for all active vehicles"""
        
        vehicles = self.db.query(Vehicle).filter(Vehicle.status == 'active').all()
        
        results = {
            'total_vehicles': len(vehicles),
            'predictions_generated': 0,
            'errors': []
        }
        
        for vehicle in vehicles:
            try:
                predictions = self.generate_predictions(vehicle.id)
                if predictions:
                    results['predictions_generated'] += 1
            except Exception as e:
                logger.error(f"Error generating predictions for vehicle {vehicle.id}: {e}")
                results['errors'].append(str(e))
        
        return results
    
    def _get_risk_level(self, probability: float) -> str:
        """Determine risk level based on probability"""
        thresholds = self.config.RISK_THRESHOLDS
        
        if probability >= thresholds['critical']:
            return 'critical'
        elif probability >= thresholds['high']:
            return 'high'
        elif probability >= thresholds['medium']:
            return 'medium'
        elif probability >= thresholds['low']:
            return 'low'
        else:
            return 'minimal'
    
    def _create_alert(self, vehicle_id: str, component: str, 
                     probability: float, risk_level: str):
        """Create alert for high-risk prediction"""
        
        alert = Alert(
            vehicle_id=vehicle_id,
            alert_type='maintenance_prediction',
            severity=risk_level,
            message=f"High risk of {component.replace('_', ' ')} detected",
            details={
                'component': component,
                'probability': probability,
                'risk_level': risk_level
            }
        )
        
        self.db.add(alert)
        logger.info(f"Created alert for vehicle {vehicle_id}: {component} ({risk_level})")
    
    def get_vehicle_predictions(self, vehicle_id: str, 
                              days_back: int = 30) -> List[Dict[str, Any]]:
        """Get historical predictions for a vehicle"""
        
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        
        predictions = self.db.query(Prediction).filter(
            and_(
                Prediction.vehicle_id == vehicle_id,
                Prediction.predicted_date >= cutoff_date
            )
        ).order_by(Prediction.predicted_date.desc()).all()
        
        return [{
            'id': p.id,
            'component': p.component,
            'probability': p.probability,
            'risk_level': p.risk_level,
            'predicted_date': p.predicted_date.isoformat(),
            'created_at': p.created_at.isoformat()
        } for p in predictions]
