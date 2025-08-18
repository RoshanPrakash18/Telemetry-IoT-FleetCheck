"""Model training pipeline for predictive maintenance"""

import pandas as pd
import numpy as np
from typing import Dict, List, Any, Tuple
from datetime import datetime, timedelta
import logging
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, roc_auc_score, precision_recall_curve
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
import joblib

from backend.database.models import VehicleTelemetry, FailureEvent
from backend.ml.features import FeatureEngineer
from backend.ml.model_registry import ModelRegistry
from config.ml_config import MLConfig

logger = logging.getLogger(__name__)

class TrainingPipeline:
    """Pipeline for training predictive maintenance models"""
    
    def __init__(self, db_session, model_registry: ModelRegistry):
        self.db = db_session
        self.model_registry = model_registry
        self.feature_engineer = FeatureEngineer()
        self.config = MLConfig()
    
    def prepare_training_data(self, component: str, days_back: int = 180) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare training data for a specific component"""
        
        # Get telemetry data
        cutoff_date = datetime.utcnow() - timedelta(days=days_back)
        telemetry_data = self.db.query(VehicleTelemetry).filter(
            VehicleTelemetry.timestamp >= cutoff_date
        ).all()
        
        if not telemetry_data:
            raise ValueError("No telemetry data found")
        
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
        
        # Get failure events for this component
        failure_events = self.db.query(FailureEvent).filter(
            FailureEvent.component_type == component
        ).all()
        
        # Create target variable
        features['failure'] = 0
        for event in failure_events:
            mask = (features['vehicle_id'] == event.vehicle_id) & \
                   (features['timestamp'] >= event.failure_date - timedelta(days=7)) & \
                   (features['timestamp'] <= event.failure_date)
            features.loc[mask, 'failure'] = 1
        
        # Prepare features and target
        feature_cols = [col for col in features.columns 
                       if col not in ['vehicle_id', 'timestamp', 'failure']]
        
        X = features[feature_cols].fillna(0)
        y = features['failure']
        
        return X, y
    
    def train_component_model(self, component: str, model_type: str = 'xgboost') -> Dict[str, Any]:
        """Train model for a specific component"""
        
        logger.info(f"Training model for {component} using {model_type}")
        
        # Prepare data
        X, y = self.prepare_training_data(component)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Handle class imbalance
        pos_weight = len(y_train[y_train == 0]) / len(y_train[y_train == 1])
        
        # Initialize model
        if model_type == 'xgboost':
            model = XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                scale_pos_weight=pos_weight,
                random_state=42
            )
        elif model_type == 'random_forest':
            model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                class_weight='balanced',
                random_state=42
            )
        else:
            raise ValueError(f"Unsupported model type: {model_type}")
        
        # Train model
        model.fit(X_train, y_train)
        
        # Evaluate model
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]
        
        # Calculate metrics
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        # Feature importance
        feature_importance = dict(zip(X.columns, model.feature_importances_))
        
        # Save model
        model_path = f"models/{component}_model.pkl"
        joblib.dump(model, model_path)
        
        # Register model
        model_info = {
            'component': component,
            'model_type': model_type,
            'auc_score': auc_score,
            'feature_importance': feature_importance,
            'training_date': datetime.utcnow(),
            'features': list(X.columns),
            'model_path': model_path
        }
        
        self.model_registry.register_model(component, model_info)
        
        logger.info(f"Successfully trained {component} model with AUC: {auc_score:.3f}")
        
        return model_info
    
    def train_all_models(self) -> Dict[str, Any]:
        """Train models for all components"""
        
        components = ['engine_failure', 'transmission_failure', 
                     'brake_failure', 'battery_failure']
        
        results = {
            'models_trained': [],
            'errors': []
        }
        
        for component in components:
            try:
                model_info = self.train_component_model(component)
                results['models_trained'].append(model_info)
            except Exception as e:
                logger.error(f"Error training {component} model: {e}")
                results['errors'].append(str(e))
        
        return results
    
    def retrain_models(self, force: bool = False) -> Dict[str, Any]:
        """Retrain models if new data is available"""
        
        last_training = self.model_registry.get_last_training_date()
        cutoff_date = datetime.utcnow() - timedelta(days=7)
        
        # Check if new data is available
        new_data = self.db.query(VehicleTelemetry).filter(
            VehicleTelemetry.timestamp >= cutoff_date
        ).count()
        
        if new_data > 0 or force:
            logger.info("Retraining models with new data")
            return self.train_all_models()
        else:
            logger.info("No new data available for retraining")
            return {'message': 'No new data available'}
