"""Tests for the FeatureEngineer class"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add the backend directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from backend.ml.features import FeatureEngineer

class TestFeatureEngineer:
    
    @pytest.fixture
    def sample_telemetry_data(self):
        """Create sample telemetry data for testing"""
        
        np.random.seed(42)
        n_vehicles = 3
        n_days = 30
        
        data = []
        for vehicle_id in range(1, n_vehicles + 1):
            for day in range(n_days):
                timestamp = datetime.now() - timedelta(days=day)
                
                # Generate realistic telemetry data
                data.append({
                    'vehicle_id': f'vehicle_{vehicle_id}',
                    'timestamp': timestamp,
                    'engine_temp': np.random.normal(85, 10),
                    'oil_pressure': np.random.normal(50, 15),
                    'rpm': np.random.normal(2000, 500),
                    'speed': np.random.normal(45, 20),
                    'fuel_level': np.random.uniform(10, 100),
                    'brake_wear': np.random.uniform(0.1, 0.9),
                    'tire_pressure': np.random.normal(35, 5),
                    'battery_voltage': np.random.normal(12.6, 0.5),
                    'driver_score': np.random.uniform(0.7, 0.95)
                })
        
        return pd.DataFrame(data)
    
    @pytest.fixture
    def feature_engineer(self):
        """Create a FeatureEngineer instance"""
        return FeatureEngineer()
    
    def test_initialization(self, feature_engineer):
        """Test FeatureEngineer initialization"""
        assert feature_engineer.window_sizes == [3, 7, 14, 30]
    
    def test_create_features_basic(self, feature_engineer, sample_telemetry_data):
        """Test basic feature creation"""
        features = feature_engineer.create_features(sample_telemetry_data)
        
        # Check that features were created
        assert isinstance(features, pd.DataFrame)
        assert len(features) > 0
        
        # Check that original columns are preserved
        original_cols = ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'fuel_level',
                        'brake_wear', 'tire_pressure', 'battery_voltage', 'driver_score']
        for col in original_cols:
            assert col in features.columns
    
    def test_statistical_features(self, feature_engineer, sample_telemetry_data):
        """Test statistical feature creation"""
        features = feature_engineer._create_statistical_features(sample_telemetry_data)
        
        # Check for expected statistical features
        expected_features = [
            'engine_temp_high', 'engine_temp_low', 'engine_temp_range',
            'oil_pressure_low', 'oil_pressure_high', 'rpm_high', 'rpm_low',
            'speed_high', 'speed_low', 'fuel_low', 'fuel_efficiency',
            'battery_low', 'battery_high', 'brake_wear_high',
            'tire_pressure_low', 'tire_pressure_high'
        ]
        
        for feature in expected_features:
            assert feature in features.columns
    
    def test_rolling_features(self, feature_engineer, sample_telemetry_data):
        """Test rolling window features"""
        features = feature_engineer._create_statistical_features(sample_telemetry_data)
        features = feature_engineer._create_rolling_features(features)
        
        # Check for rolling features
        for window in [3, 7, 14, 30]:
            for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
                assert f'{col}_mean_{window}d' in features.columns
                assert f'{col}_std_{window}d' in features.columns
                assert f'{col}_max_{window}d' in features.columns
                assert f'{col}_min_{window}d' in features.columns
    
    def test_lag_features(self, feature_engineer, sample_telemetry_data):
        """Test lag features"""
        features = feature_engineer._create_statistical_features(sample_telemetry_data)
        features = feature_engineer._create_rolling_features(features)
        features = feature_engineer._create_lag_features(features)
        
        # Check for lag features
        for lag in [1, 3, 7]:
            for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
                assert f'{col}_lag_{lag}' in features.columns
    
    def test_rate_features(self, feature_engineer, sample_telemetry_data):
        """Test rate of change features"""
        features = feature_engineer._create_statistical_features(sample_telemetry_data)
        features = feature_engineer._create_rolling_features(features)
        features = feature_engineer._create_lag_features(features)
        features = feature_engineer._create_rate_features(features)
        
        # Check for rate features
        for col in ['engine_temp', 'oil_pressure', 'rpm', 'speed', 'battery_voltage']:
            assert f'{col}_rate' in features.columns
            assert f'{col}_abs_rate' in features.columns
    
    def test_health_indicators(self, feature_engineer, sample_telemetry_data):
        """Test health indicator features"""
        features = feature_engineer._create_statistical_features(sample_telemetry_data)
        features = feature_engineer._create_rolling_features(features)
        features = feature_engineer._create_lag_features(features)
        features = feature_engineer._create_rate_features(features)
        features = feature_engineer._create_health_indicators(features)
        
        # Check for health indicators
        expected_health_features = [
            'engine_health_score', 'battery_health_score',
            'overall_health_score', 'high_risk', 'maintenance_urgency'
        ]
        
        for feature in expected_health_features:
            assert feature in features.columns
    
    def test_feature_ranges(self, feature_engineer, sample_telemetry_data):
        """Test that features have reasonable ranges"""
        features = feature_engineer.create_features(sample_telemetry_data)
        
        # Check health scores are between 0 and 100
        if 'engine_health_score' in features.columns:
            assert features['engine_health_score'].min() >= 0
            assert features['engine_health_score'].max() <= 100
        
        if 'battery_health_score' in features.columns:
            assert features['battery_health_score'].min() >= 0
            assert features['battery_health_score'].max() <= 100
        
        # Check binary indicators are 0 or 1
        binary_features = ['engine_temp_high', 'engine_temp_low', 'high_risk']
        for feature in binary_features:
            if feature in features.columns:
                assert set(features[feature].unique()).issubset({0, 1})
    
    def test_no_nan_values(self, feature_engineer, sample_telemetry_data):
        """Test that NaN values are handled properly"""
        features = feature_engineer.create_features(sample_telemetry_data)
        
        # Should have no NaN values
        assert not features.isnull().any().any()
    
    def test_empty_dataframe(self, feature_engineer):
        """Test handling of empty dataframe"""
        empty_df = pd.DataFrame()
        
        # Should handle empty dataframe gracefully
        with pytest.raises(Exception):
            feature_engineer.create_features(empty_df)
    
    def test_single_vehicle(self, feature_engineer):
        """Test with single vehicle data"""
        data = pd.DataFrame({
            'vehicle_id': ['vehicle_1'] * 10,
            'timestamp': pd.date_range(start='2024-01-01', periods=10, freq='D'),
            'engine_temp': [85] * 10,
            'oil_pressure': [50] * 10,
            'rpm': [2000] * 10,
            'speed': [45] * 10,
            'fuel_level': [50] * 10,
            'brake_wear': [0.5] * 10,
            'tire_pressure': [35] * 10,
            'battery_voltage': [12.6] * 10,
            'driver_score': [0.85] * 10
        })
        
        features = feature_engineer.create_features(data)
        assert isinstance(features, pd.DataFrame)
        assert len(features) > 0
    
    def test_get_feature_names(self, feature_engineer):
        """Test get_feature_names method"""
        feature_names = feature_engineer.get_feature_names()
        
        assert isinstance(feature_names, list)
        assert len(feature_names) > 0
        assert all(isinstance(name, str) for name in feature_names)
