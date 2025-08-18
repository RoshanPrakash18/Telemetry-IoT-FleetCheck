"""Feature engineering utilities for predictive maintenance models"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)

class FeatureEngineer:
    """Feature engineering for vehicle telemetry data"""
    
    def __init__(self):
        self.window_sizes = [3, 7, 14, 30]  # days for rolling features
        self._feature_names = []
        
    def create_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create features from raw telemetry data"""
        
        if df.empty:
            raise ValueError("Cannot create features from empty dataframe")
            
        # Ensure timestamp is datetime
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        df = df.sort_values(['vehicle_id', 'timestamp'])
        
        # Basic statistical features
        features = self._create_statistical_features(df)
        
        # Rolling window features
        features = self._create_rolling_features(features)
        
        # Lag features
        features = self._create_lag_features(features)
        
        # Rate of change features
        features = self._create_rate_features(features)
        
        # Health indicators
        features = self._create_health_indicators(features)
        
        # Fill NaN values with 0 for features that might have NaNs
        features = features.fillna(0)
        
        # Store actual feature names
        self._feature_names = [col for col in features.columns 
                             if col not in ['vehicle_id', 'timestamp']]
        
        return features
    
    def _create_statistical_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create basic statistical features"""
        
        features = df.copy()
        
        # Temperature indicators
        features['engine_temp_high'] = (features['engine_temp'] > 95).astype(int)
        features['engine_temp_low'] = (features['engine_temp'] < 70).astype(int)
        
        # Calculate range per vehicle using groupby transform
        features['engine_temp_range'] = features.groupby('vehicle_id')['engine_temp'].transform(
            lambda x: x.max() - x.min()
        )
        
        # Pressure indicators
        features['oil_pressure_low'] = (features['oil_pressure'] < 20).astype(int)
        features['oil_pressure_high'] = (features['oil_pressure'] > 80).astype(int)
        
        # RPM indicators
        features['rpm_high'] = (features['rpm'] > 4000).astype(int)
        features['rpm_low'] = (features['rpm'] < 800).astype(int)
        
        # Speed indicators
        features['speed_high'] = (features['speed'] > 80).astype(int)
        features['speed_low'] = (features['speed'] < 10).astype(int)
        
        # Fuel indicators
        features['fuel_low'] = (features['fuel_level'] < 15).astype(int)
        features['fuel_efficiency'] = features['speed'] / (features['fuel_level'] + 1)
        
        # Battery indicators
        features['battery_low'] = (features['battery_voltage'] < 12.0).astype(int)
        features['battery_high'] = (features['battery_voltage'] > 14.5).astype(int)
        
        # Brake indicators
        features['brake_wear_high'] = (features['brake_wear'] > 0.7).astype(int)
        
        # Tire indicators
        features['tire_pressure_low'] = (features['tire_pressure'] < 28).astype(int)
        features['tire_pressure_high'] = (features['tire_pressure'] > 45).astype(int)
        
        return features
    
    def _create_rolling_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create rolling window features"""
        
        features = df.copy()
        
        for window in self.window_sizes:
            # Rolling statistics for key metrics
            for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
                if col in features.columns:
                    features[f'{col}_mean_{window}d'] = features.groupby('vehicle_id')[col].transform(
                        lambda x: x.rolling(window=window, min_periods=1).mean()
                    )
                    features[f'{col}_std_{window}d'] = features.groupby('vehicle_id')[col].transform(
                        lambda x: x.rolling(window=window, min_periods=1).std()
                    )
                    features[f'{col}_max_{window}d'] = features.groupby('vehicle_id')[col].transform(
                        lambda x: x.rolling(window=window, min_periods=1).max()
                    )
                    features[f'{col}_min_{window}d'] = features.groupby('vehicle_id')[col].transform(
                        lambda x: x.rolling(window=window, min_periods=1).min()
                    )
        
        return features
    
    def _create_lag_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create lag features"""
        
        features = df.copy()
        
        # Create lag features for key metrics
        lag_periods = [1, 3, 7]
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
            if col in features.columns:
                for lag in lag_periods:
                    features[f'{col}_lag_{lag}'] = features.groupby('vehicle_id')[col].shift(lag)
        
        return features
    
    def _create_rate_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create rate of change features"""
        
        features = df.copy()
        
        # Calculate rate of change
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
            if col in features.columns:
                features[f'{col}_rate'] = features.groupby('vehicle_id')[col].diff()
                features[f'{col}_abs_rate'] = features[f'{col}_rate'].abs()
        
        return features
    
    def _create_health_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Create composite health indicators"""
        
        features = df.copy()
        
        # Engine health score (0-100, higher is better)
        temp_score = 100 - (features['engine_temp'] - 85).abs().clip(0, 30) * 3.33
        oil_score = 100 - (features['oil_pressure'] - 50).abs().clip(0, 30) * 3.33
        rpm_score = 100 - (features['rpm'] - 2000).abs().clip(0, 1000) * 0.1
        
        features['engine_health_score'] = (temp_score + oil_score + rpm_score) / 3
        
        # Battery health score
        battery_score = 100 - (features['battery_voltage'] - 12.6).abs().clip(0, 2) * 50
        features['battery_health_score'] = battery_score
        
        # Overall vehicle health score
        health_scores = ['engine_health_score', 'battery_health_score']
        if all(score in features.columns for score in health_scores):
            features['overall_health_score'] = features[health_scores].mean(axis=1)
        
        # Risk indicators
        features['high_risk'] = (
            (features['engine_temp'] > 100) |
            (features['oil_pressure'] < 15) |
            (features['battery_voltage'] < 11.5)
        ).astype(int)
        
        # Maintenance urgency
        features['maintenance_urgency'] = (
            features['brake_wear'] * 0.3 +
            (100 - features['engine_health_score']) * 0.4 +
            (100 - features['battery_health_score']) * 0.3
        )
        
        return features
    
    def get_feature_names(self) -> List[str]:
        """Get list of feature names created by this engineer"""
        
        if not self._feature_names:
            # Return expected feature names if create_features hasn't been called
            return self._get_expected_feature_names()
        
        return self._feature_names
    
    def _get_expected_feature_names(self) -> List[str]:
        """Get expected feature names based on feature creation logic"""
        
        base_features = [
            'engine_temp', 'oil_pressure', 'rpm', 'speed', 'fuel_level',
            'brake_wear', 'tire_pressure', 'battery_voltage'
        ]
        
        statistical_features = [
            'engine_temp_high', 'engine_temp_low', 'engine_temp_range',
            'oil_pressure_low', 'oil_pressure_high', 'rpm_high', 'rpm_low',
            'speed_high', 'speed_low', 'fuel_low', 'fuel_efficiency',
            'battery_low', 'battery_high', 'brake_wear_high',
            'tire_pressure_low', 'tire_pressure_high'
        ]
        
        # Rolling features
        rolling_features = []
        for window in self.window_sizes:
            for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
                rolling_features.extend([
                    f'{col}_mean_{window}d',
                    f'{col}_std_{window}d',
                    f'{col}_max_{window}d',
                    f'{col}_min_{window}d'
                ])
        
        # Lag features
        lag_features = []
        lag_periods = [1, 3, 7]
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
            for lag in lag_periods:
                lag_features.append(f'{col}_lag_{lag}')
        
        # Rate features
        rate_features = []
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
            rate_features.extend([f'{col}_rate', f'{col}_abs_rate'])
        
        # Health features
        health_features = [
            'engine_health_score', 'battery_health_score', 'overall_health_score',
            'high_risk', 'maintenance_urgency'
        ]
        
        return (base_features + statistical_features + rolling_features + 
                lag_features + rate_features + health_features)
