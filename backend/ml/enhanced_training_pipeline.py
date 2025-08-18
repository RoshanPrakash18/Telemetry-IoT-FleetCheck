"""Enhanced training pipeline with advanced features and hyperparameter tuning"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional, Any
import joblib
import logging
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, classification_report, confusion_matrix
import warnings
warnings.filterwarnings('ignore')

from backend.ml.advanced_features import AdvancedFeatureEngineer
from backend.ml.model_registry import ModelRegistry
from backend.database.models import VehicleTelemetry, FailureEvent, WeatherData


class EnhancedTrainingPipeline:
    """Enhanced training pipeline with advanced features and hyperparameter tuning"""
    
    def __init__(self, db_session, model_registry: ModelRegistry):
        """Initialize the enhanced training pipeline"""
        self.db = db_session
        self.model_registry = model_registry
        self.feature_engineer = AdvancedFeatureEngineer()
        self.logger = logging.getLogger(__name__)
        
        # Component configurations
        self.component_configs = {
            'engine_failure': {
                'features': ['engine_temp', 'oil_pressure', 'rpm', 'coolant_temp', 'oil_quality'],
                'threshold_days': 7,
                'model_type': 'random_forest'
            },
            'brake_failure': {
                'features': ['brake_wear', 'brake_temp', 'brake_pressure', 'speed'],
                'threshold_days': 14,
                'model_type': 'gradient_boost'
            },
            'transmission_failure': {
                'features': ['transmission_temp', 'rpm', 'speed', 'engine_temp'],
                'threshold_days': 10,
                'model_type': 'random_forest'
            },
            'battery_failure': {
                'features': ['battery_voltage', 'engine_temp', 'rpm'],
                'threshold_days': 30,
                'model_type': 'logistic_regression'
            }
        }
        
        # Model configurations
        self.model_configs = {
            'random_forest': {
                'class': RandomForestClassifier,
                'params': {
                    'n_estimators': [100, 200, 300],
                    'max_depth': [10, 20, None],
                    'min_samples_split': [2, 5, 10],
                    'min_samples_leaf': [1, 2, 4]
                }
            },
            'gradient_boost': {
                'class': GradientBoostingClassifier,
                'params': {
                    'n_estimators': [100, 200],
                    'learning_rate': [0.01, 0.1, 0.2],
                    'max_depth': [3, 5, 7],
                    'min_samples_split': [2, 5]
                }
            },
            'logistic_regression': {
                'class': LogisticRegression,
                'params': {
                    'C': [0.1, 1.0, 10.0],
                    'penalty': ['l1', 'l2'],
                    'solver': ['liblinear']
                }
            }
        }
    
    def prepare_enhanced_training_data(self, component_type: str, days_back: int = 30) -> Tuple[pd.DataFrame, pd.Series]:
        """Prepare enhanced training data with weather and failure events"""
        
        # Get telemetry data
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days_back)
        
        telemetry_data = self.db.query(VehicleTelemetry).filter(
            VehicleTelemetry.timestamp >= start_date,
            VehicleTelemetry.timestamp <= end_date
        ).all()
        
        # Get failure events
        failure_events = self.db.query(FailureEvent).filter(
            FailureEvent.failure_date >= start_date,
            FailureEvent.component_type == component_type
        ).all()
        
        # Get weather data
        weather_data = self.db.query(WeatherData).filter(
            WeatherData.timestamp >= start_date,
            WeatherData.timestamp <= end_date
        ).all()
        
        if not telemetry_data:
            raise ValueError("No telemetry data found")
        
        # Convert to DataFrame
        telemetry_df = pd.DataFrame([{
            'vehicle_id': t.vehicle_id,
            'timestamp': t.timestamp,
            'engine_temp': t.engine_temp,
            'oil_pressure': t.oil_pressure,
            'rpm': t.rpm,
            'speed': t.speed,
            'fuel_level': t.fuel_level,
            'odometer': t.odometer,
            'brake_wear': t.brake_wear,
            'battery_voltage': t.battery_voltage,
            'vibration_x': t.vibration_x,
            'vibration_y': t.vibration_y,
            'vibration_z': t.vibration_z,
            'coolant_temp': t.coolant_temp,
            'transmission_temp': t.transmission_temp,
            'brake_temp': t.brake_temp,
            'brake_pressure': t.brake_pressure,
            'oil_quality': t.oil_quality
        } for t in telemetry_data])
        
        # Create failure labels
        failure_df = pd.DataFrame([{
            'vehicle_id': f.vehicle_id,
            'failure_date': f.failure_date,
            'component_type': f.component_type
        } for f in failure_events])
        
        # Create weather DataFrame
        weather_df = pd.DataFrame([{
            'timestamp': w.timestamp,
            'temperature': w.temperature,
            'humidity': w.humidity,
            'pressure': w.pressure
        } for w in weather_data])
        
        # Merge data
        if not weather_df.empty:
            telemetry_df = pd.merge_asof(
                telemetry_df.sort_values('timestamp'),
                weather_df.sort_values('timestamp'),
                on='timestamp',
                direction='backward'
            )
        
        # Create features
        features = self.create_advanced_features(telemetry_df, component_type)
        
        # Create labels
        labels = self.create_failure_labels(features, failure_df, component_type)
        
        return features, labels
    
    def create_advanced_features(self, df: pd.DataFrame, component_type: str) -> pd.DataFrame:
        """Create advanced features for the given component type"""
        
        features = df.copy()
        
        # Rolling statistics
        window_sizes = [3, 7, 14]
        for window in window_sizes:
            for col in self.component_configs[component_type]['features']:
                if col in features.columns:
                    features[f'{col}_mean_{window}'] = features[col].rolling(window=window).mean()
                    features[f'{col}_std_{window}'] = features[col].rolling(window=window).std()
                    features[f'{col}_max_{window}'] = features[col].rolling(window=window).max()
                    features[f'{col}_min_{window}'] = features[col].rolling(window=window).min()
        
        # Rate of change features
        for col in self.component_configs[component_type]['features']:
            if col in features.columns:
                features[f'{col}_rate'] = features[col].diff()
                features[f'{col}_accel'] = features[f'{col}_rate'].diff()
        
        # Interaction features
        if 'engine_temp' in features.columns and 'coolant_temp' in features.columns:
            features['temp_ratio'] = features['engine_temp'] / (features['coolant_temp'] + 1e-6)
        
        if 'vibration_x' in features.columns and 'vibration_y' in features.columns:
            features['vibration_magnitude'] = np.sqrt(
                features['vibration_x']**2 + features['vibration_y']**2
            )
        
        # Fill NaN values
        features = features.fillna(method='ffill').fillna(0)
        
        return features
    
    def create_failure_labels(self, features: pd.DataFrame, failure_df: pd.DataFrame, component_type: str) -> pd.Series:
        """Create failure labels based on failure events"""
        
        labels = pd.Series(0, index=features.index)
        
        if not failure_df.empty:
            component_failures = failure_df[failure_df['component_type'] == component_type]
            
            for _, failure in component_failures.iterrows():
                failure_date = failure['failure_date']
                vehicle_id = failure['vehicle_id']
                
                # Mark failures within threshold days
                threshold = self.component_configs[component_type]['threshold_days']
                mask = (
                    (features['vehicle_id'] == vehicle_id) &
                    (features['timestamp'] >= failure_date - timedelta(days=threshold)) &
                    (features['timestamp'] <= failure_date)
                )
                labels[mask] = 1
        
        return labels
    
    def remove_outliers(self, X: pd.DataFrame, y: pd.Series, threshold: float = 3.0) -> Tuple[pd.DataFrame, pd.Series]:
        """Remove outliers using z-score method"""
        
        # Calculate z-scores
        z_scores = np.abs((X - X.mean()) / X.std())
        
        # Create mask for outliers
        outlier_mask = (z_scores < threshold).all(axis=1)
        
        # Remove outliers
        X_clean = X[outlier_mask]
        y_clean = y[outlier_mask]
        
        self.logger.info(f"Removed {len(X) - len(X_clean)} outliers")
        
        return X_clean, y_clean
    
    def hyperparameter_tuning(self, X: pd.DataFrame, y: pd.Series, model_type: str) -> Dict[str, Any]:
        """Perform hyperparameter tuning for the given model type"""
        
        if model_type not in self.model_configs:
            raise ValueError(f"Unknown model type: {model_type}")
        
        config = self.model_configs[model_type]
        model_class = config['class']
        param_grid = config['params']
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42, stratify=y
        )
        
        # Scale features
        scaler = StandardScaler()
        X_train_scaled = scaler.fit_transform(X_train)
        X_test_scaled = scaler.transform(X_test)
        
        # Grid search
        grid_search = GridSearchCV(
            model_class(),
            param_grid,
            cv=5,
            scoring='roc_auc',
            n_jobs=-1,
            verbose=1
        )
        
        grid_search.fit(X_train_scaled, y_train)
        
        # Evaluate best model
        best_model = grid_search.best_estimator_
        y_pred_proba = best_model.predict_proba(X_test_scaled)[:, 1]
        auc_score = roc_auc_score(y_test, y_pred_proba)
        
        return {
            'best_params': grid_search.best_params_,
            'best_score': grid_search.best_score_,
            'test_auc': auc_score,
            'model': best_model,
            'scaler': scaler
        }
    
    def train_component_model(self, component_type: str, use_hyperparameter_tuning: bool = True) -> Dict[str, Any]:
        """Train a model for the specified component type"""
        
        self.logger.info(f"Training model for {component_type}")
        
        # Prepare data
        X, y = self.prepare_enhanced_training_data(component_type)
        
        # Remove outliers
        X_clean, y_clean = self.remove_outliers(X, y)
        
        # Select features
        feature_cols = [col for col in X_clean.columns 
                       if col not in ['vehicle_id', 'timestamp', 'failure']]
        
        X_features = X_clean[feature_cols]
        
        # Train model
        model_type = self.component_configs[component_type]['model_type']
        
        if use_hyperparameter_tuning:
            tuning_result = self.hyperparameter_tuning(X_features, y_clean, model_type)
            model = tuning_result['model']
            scaler = tuning_result['scaler']
            best_params = tuning_result['best_params']
            auc_score = tuning_result['test_auc']
        else:
            # Use default parameters
            config = self.model_configs[model_type]
            model_class = config['class']
            model = model_class(random_state=42)
            
            scaler = StandardScaler()
            X_scaled = scaler.fit_transform(X_features)
            
            # Simple train/test split
            X_train, X_test, y_train, y_test = train_test_split(
                X_scaled, y_clean, test_size=0.2, random_state=42, stratify=y_clean
            )
            
            model.fit(X_train, y_train)
            y_pred_proba = model.predict_proba(X_test)[:, 1]
            auc_score = roc_auc_score(y_test, y_pred_proba)
            best_params = model.get_params()
        
        # Feature importance
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(feature_cols, model.feature_importances_))
        else:
            feature_importance = {}
        
        # Save model
        model_path = f"backend/ml/models/{component_type}_model.pkl"
        scaler_path = f"backend/ml/models/{component_type}_scaler.pkl"
        
        joblib.dump(model, model_path)
        joblib.dump(scaler, scaler_path)
        
        # Register model
        model_info = {
            'component': component_type,
            'model_type': model_type,
            'auc_score': auc_score,
            'feature_importance': feature_importance,
            'training_samples': len(X_clean),
            'model_path': model_path,
            'scaler_path': scaler_path,
            'best_params': best_params,
            'training_date': datetime.utcnow()
        }
        
        self.model_registry.register_model(model_info)
        
        return model_info
    
    def train_all_enhanced_models(self, use_hyperparameter_tuning: bool = True) -> Dict[str, Any]:
        """Train models for all component types"""
        
        results = {}
        models_trained = []
        
        for component_type in self.component_configs.keys():
            try:
                model_info = self.train_component_model(component_type, use_hyperparameter_tuning)
                models_trained.append(model_info)
                results[component_type] = model_info
            except Exception as e:
                self.logger.error(f"Failed to train {component_type}: {str(e)}")
                results[component_type] = {'error': str(e)}
        
        # Summary
        successful_models = [m for m in models_trained if 'error' not in m]
        summary = {
            'total_models': len(self.component_configs),
            'successful_models': len(successful_models),
            'failed_models': len(self.component_configs) - len(successful_models),
            'average_auc': np.mean([m['auc_score'] for m in successful_models]) if successful_models else 0,
            'training_timestamp': datetime.utcnow()
        }
        
        return {
            'models_trained': models_trained,
            'summary': summary
        }
    
    def retrain_enhanced_models(self, force: bool = False) -> Dict[str, Any]:
        """Retrain models if new data is available"""
        
        # Check if new data is available
        last_training = self.model_registry.get_last_training_date()
        
        if last_training:
            new_data_count = self.db.query(VehicleTelemetry).filter(
                VehicleTelemetry.timestamp > last_training
            ).count()
            
            if new_data_count < 100 and not force:
                return {
                    'message': 'Insufficient new data for retraining',
                    'new_data_points': new_data_count,
                    'threshold': 100
                }
        
        # Retrain all models
        return self.train_all_enhanced_models()
    
    def generate_training_report(self) -> Dict[str, Any]:
        """Generate comprehensive training report"""
        
        models = self.model_registry.get_all_models()
        
        report = {
            'models': models,
            'summary': {
                'total_models': len(models),
                'average_auc': np.mean([m.get('auc_score', 0) for m in models]) if models else 0,
                'latest_training': max([m.get('training_date', datetime.min) for m in models]) if models else None,
                'components': list(set([m.get('component') for m in models]))
            }
        }
        
        return report
