"""ML Configuration for Fleet Predictive Maintenance"""

class MLConfig:
    """Configuration for ML models and predictions"""
    
    # Risk thresholds for predictions
    RISK_THRESHOLDS = {
        'critical': 0.9,
        'high': 0.7,
        'medium': 0.5,
        'low': 0.3
    }
    
    # Model configurations
    MODEL_CONFIGS = {
        'engine_failure': {
            'features': ['engine_temp', 'oil_pressure', 'rpm'],
            'threshold': 0.7
        },
        'transmission_failure': {
            'features': ['rpm', 'speed', 'engine_temp'],
            'threshold': 0.7
        },
        'brake_failure': {
            'features': ['brake_wear', 'speed'],
            'threshold': 0.8
        },
        'battery_failure': {
            'features': ['battery_voltage'],
            'threshold': 0.6
        }
    }