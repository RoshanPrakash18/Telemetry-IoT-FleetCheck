"""Configuration for enhanced training pipeline"""

from dataclasses import dataclass
from typing import Dict, List, Any, Optional
import os

@dataclass
class TrainingConfig:
    """Configuration for enhanced training pipeline"""
    
    # Model configurations
    model_configs: Dict[str, Dict[str, Any]] = None
    
    # Feature engineering
    feature_config: Dict[str, Any] = None
    
    # Hyperparameter tuning
    hyperparameter_config: Dict[str, Any] = None
    
    # Data processing
    data_config: Dict[str, Any] = None
    
    # Validation
    validation_config: Dict[str, Any] = None
    
    # Monitoring
    monitoring_config: Dict[str, Any] = None
    
    def __post_init__(self):
        """Initialize default configurations"""
        if self.model_configs is None:
            self.model_configs = {
                'engine_failure': {
                    'model_type': 'random_forest',
                    'target_column': 'failure',
                    'features': [
                        'engine_temp', 'oil_pressure', 'rpm', 'vibration_x',
                        'vibration_y', 'vibration_z', 'coolant_temp', 'oil_quality'
                    ],
                    'threshold': 0.7,
                    'class_weight': 'balanced'
                },
                'brake_failure': {
                    'model_type': 'gradient_boosting',
                    'target_column': 'failure',
                    'features': [
                        'brake_wear', 'brake_temp', 'brake_pressure', 'speed',
                        'vibration_x', 'vibration_y', 'vibration_z'
                    ],
                    'threshold': 0.75,
                    'class_weight': 'balanced'
                },
                'transmission_failure': {
                    'model_type': 'xgboost',
                    'target_column': 'failure',
                    'features': [
                        'transmission_temp', 'rpm', 'speed', 'engine_temp',
                        'oil_pressure', 'vibration_x', 'vibration_y', 'vibration_z'
                    ],
                    'threshold': 0.8,
                    'class_weight': 'balanced'
                },
                'battery_failure': {
                    'model_type': 'random_forest',
                    'target_column': 'failure',
                    'features': [
                        'battery_voltage', 'engine_temp', 'rpm', 'vibration_x',
                        'vibration_y', 'vibration_z', 'coolant_temp'
                    ],
                    'threshold': 0.65,
                    'class_weight': 'balanced'
                }
            }
        
        if self.feature_config is None:
            self.feature_config = {
                'rolling_windows': [3, 7, 14, 30],
                'statistical_features': ['mean', 'std', 'min', 'max', 'skew', 'kurtosis'],
                'lag_features': [1, 2, 3, 7],
                'ratio_features': [
                    'engine_temp/oil_pressure',
                    'vibration_x/vibration_y',
                    'brake_temp/brake_pressure'
                ],
                'interaction_features': [
                    'engine_temp * rpm',
                    'vibration_x * vibration_y',
                    'brake_temp * speed'
                ],
                'threshold_features': {
                    'engine_temp': [90, 95, 100],
                    'oil_pressure': [40, 35, 30],
                    'brake_temp': [200, 250, 300]
                }
            }
        
        if self.hyperparameter_config is None:
            self.hyperparameter_config = {
                'random_forest': {
                    'n_estimators': [100, 200, 300],
                    'max_depth': [5, 10, 15, None],
                    'min_samples_split': [2, 5, 10],
                    'min_samples_leaf': [1, 2, 4],
                    'max_features': ['sqrt', 'log2', None]
                },
                'gradient_boosting': {
                    'n_estimators': [100, 200, 300],
                    'learning_rate': [0.01, 0.1, 0.2],
                    'max_depth': [3, 5, 7],
                    'min_samples_split': [2, 5, 10],
                    'min_samples_leaf': [1, 2, 4]
                },
                'xgboost': {
                    'n_estimators': [100, 200, 300],
                    'learning_rate': [0.01, 0.1, 0.2],
                    'max_depth': [3, 5, 7],
                    'min_child_weight': [1, 3, 5],
                    'subsample': [0.8, 0.9, 1.0],
                    'colsample_bytree': [0.8, 0.9, 1.0]
                }
            }
        
        if self.data_config is None:
            self.data_config = {
                'min_samples_per_class': 50,
                'test_size': 0.2,
                'validation_size': 0.2,
                'random_state': 42,
                'days_back': 90,
                'sampling_strategy': 'SMOTE',
                'outlier_threshold': 3.0,
                'missing_value_threshold': 0.1
            }
        
        if self.validation_config is None:
            self.validation_config = {
                'cv_folds': 5,
                'scoring_metrics': ['accuracy', 'precision', 'recall', 'f1', 'auc'],
                'early_stopping_rounds': 10,
                'validation_metric': 'auc',
                'min_improvement': 0.001
            }
        
        if self.monitoring_config is None:
            self.monitoring_config = {
                'log_level': 'INFO',
                'enable_mlflow': True,
                'mlflow_tracking_uri': os.getenv('MLFLOW_TRACKING_URI', 'http://localhost:5000'),
                'experiment_name': 'fleet_failure_prediction',
                'model_registry_uri': os.getenv('MODEL_REGISTRY_URI', 'http://localhost:5001'),
                'enable_prometheus': True,
                'prometheus_port': 8000,
                'enable_grafana': True,
                'grafana_dashboard_id': 'fleet-ml-monitoring'
            }


# Global configuration instance
ENHANCED_TRAINING_CONFIG = TrainingConfig()

# Component-specific configurations
COMPONENT_CONFIGS = {
    'engine_failure': {
        'failure_types': ['overheating', 'oil_pressure_low', 'coolant_leak'],
        'warning_thresholds': {
            'engine_temp': 95,
            'oil_pressure': 35,
            'coolant_temp': 100
        },
        'critical_thresholds': {
            'engine_temp': 105,
            'oil_pressure': 25,
            'coolant_temp': 110
        }
    },
    'brake_failure': {
        'failure_types': ['brake_wear', 'brake_overheating', 'brake_fluid_leak'],
        'warning_thresholds': {
            'brake_wear': 7,
            'brake_temp': 200,
            'brake_pressure': 45
        },
        'critical_thresholds': {
            'brake_wear': 10,
            'brake_temp': 300,
            'brake_pressure': 35
        }
    },
    'transmission_failure': {
        'failure_types': ['transmission_overheating', 'gear_slippage', 'fluid_leak'],
        'warning_thresholds': {
            'transmission_temp': 100,
            'rpm': 3000,
            'speed': 80
        },
        'critical_thresholds': {
            'transmission_temp': 120,
            'rpm': 3500,
            'speed': 100
        }
    },
    'battery_failure': {
        'failure_types': ['battery_degradation', 'charging_failure', 'terminal_corrosion'],
        'warning_thresholds': {
            'battery_voltage': 12.0,
            'engine_temp': 95,
            'rpm': 2800
        },
        'critical_thresholds': {
            'battery_voltage': 11.5,
            'engine_temp': 105,
            'rpm': 3200
        }
    }
}

# Feature importance configurations
FEATURE_IMPORTANCE_CONFIG = {
    'top_n_features': 20,
    'min_importance_threshold': 0.01,
    'correlation_threshold': 0.9,
    'enable_shap_analysis': True,
    'shap_sample_size': 1000
}

# Model performance thresholds
PERFORMANCE_THRESHOLDS = {
    'min_auc_score': 0.7,
    'min_precision': 0.6,
    'min_recall': 0.6,
    'min_f1_score': 0.65,
    'max_overfitting_ratio': 1.2
}

# Alert configurations
ALERT_CONFIGS = {
    'model_degradation_threshold': 0.05,
    'data_drift_threshold': 0.1,
    'performance_degradation_threshold': 0.1,
    'notification_channels': ['email', 'slack', 'webhook'],
    'alert_frequency': 'daily'
}

# Deployment configurations
DEPLOYMENT_CONFIGS = {
    'model_format': 'pickle',
    'model_compression': True,
    'model_versioning': True,
    'rollback_threshold': 0.05,
    'canary_deployment': True,
    'canary_percentage': 10
}

# Logging configurations
LOGGING_CONFIG = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'standard': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s'
        },
        'detailed': {
            'format': '%(asctime)s [%(levelname)s] %(name)s: %(message)s [%(filename)s:%(lineno)d]'
        }
    },
    'handlers': {
        'default': {
            'level': 'INFO',
            'formatter': 'standard',
            'class': 'logging.StreamHandler',
        },
        'file': {
            'level': 'DEBUG',
            'formatter': 'detailed',
            'class': 'logging.FileHandler',
            'filename': 'enhanced_training.log',
            'mode': 'a'
        }
    },
    'loggers': {
        'enhanced_training': {
            'handlers': ['default', 'file'],
            'level': 'DEBUG',
            'propagate': False
        }
    }
}

# Export all configurations
__all__ = [
    'ENHANCED_TRAINING_CONFIG',
    'COMPONENT_CONFIGS',
    'FEATURE_IMPORTANCE_CONFIG',
    'PERFORMANCE_THRESHOLDS',
    'ALERT_CONFIGS',
    'DEPLOYMENT_CONFIGS',
    'LOGGING_CONFIG'
]
