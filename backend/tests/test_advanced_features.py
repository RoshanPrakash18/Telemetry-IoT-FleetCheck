"""
Comprehensive tests for advanced feature engineering module
"""

import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from ml.advanced_features import AdvancedFeatureEngineer


class TestAdvancedFeatureEngineer:
    """Test suite for AdvancedFeatureEngineer class"""
    
    @pytest.fixture
    def sample_data(self):
        """Create sample telemetry data for testing"""
        np.random.seed(42)
        n_samples = 1000
        
        # Create synthetic telemetry data
        timestamps = pd.date_range(
            start='2024-01-01', 
            periods=n_samples, 
            freq='1H'
        )
        
        data = {
            'timestamp': timestamps,
            'engine_temperature': 85 + 10 * np.sin(np.arange(n_samples) * 0.1) + np.random.normal(0, 2, n_samples),
            'engine_oil_pressure': 45 + 5 * np.cos(np.arange(n_samples) * 0.05) + np.random.normal(0, 1, n_samples),
            'engine_speed': 2000 + 500 * np.sin(np.arange(n_samples) * 0.02) + np.random.normal(0, 100, n_samples),
            'transmission_temperature': 80 + 8 * np.sin(np.arange(n_samples) * 0.08) + np.random.normal(0, 1.5, n_samples),
            'brake_temperature': 150 + 20 * np.sin(np.arange(n_samples) * 0.15) + np.random.normal(0, 5, n_samples),
            'battery_voltage': 13.5 + 0.5 * np.sin(np.arange(n_samples) * 0.03) + np.random.normal(0, 0.1, n_samples),
            'vehicle_speed': 60 + 20 * np.sin(np.arange(n_samples) * 0.04) + np.random.normal(0, 5, n_samples),
            'acceleration': np.random.normal(0, 2, n_samples),
            'brake_pressure': np.random.exponential(50, n_samples),
            'brake_pad_thickness': 8 - 0.01 * np.arange(n_samples) + np.random.normal(0, 0.1, n_samples),
            'tire_pressure': 32 + 2 * np.sin(np.arange(n_samples) * 0.1) + np.random.normal(0, 0.5, n_samples),
            'oil_quality': 95 - 0.05 * np.arange(n_samples) + np.random.normal(0, 1, n_samples),
            'vibration_x': np.random.normal(0, 0.1, n_samples),
            'vibration_y': np.random.normal(0, 0.08, n_samples),
            'vibration_z': np.random.normal(0, 0.12, n_samples),
            'coolant_temperature': 90 + 8 * np.sin(np.arange(n_samples) * 0.07) + np.random.normal(0, 2, n_samples),
            'ambient_temperature': 25 + 10 * np.sin(np.arange(n_samples) * 0.06) + np.random.normal(0, 3, n_samples),
            'humidity': 60 + 15 * np.sin(np.arange(n_samples) * 0.04) + np.random.normal(0, 5, n_samples)
        }
        
        df = pd.DataFrame(data)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        return df
    
    @pytest.fixture
    def feature_engineer(self):
        """Create AdvancedFeatureEngineer instance"""
        config = {
            'vibration_analysis': True,
            'time_series_features': True,
            'correlation_analysis': True,
            'health_indicators': True,
            'weather_integration': True,
            'driver_behavior': True,
            'degradation_analysis': True
        }
        return AdvancedFeatureEngineer(config)
    
    def test_initialization(self, feature_engineer):
        """Test proper initialization of AdvancedFeatureEngineer"""
        assert feature_engineer.config is not None
        assert hasattr(feature_engineer, 'scaler')
        assert hasattr(feature_engineer, 'feature_names')
        assert len(feature_engineer.feature_names) == 0
    
    def test_vibration_features(self, feature_engineer, sample_data):
        """Test vibration analysis features"""
        vibration_cols = ['vibration_x', 'vibration_y', 'vibration_z']
        features = feature_engineer.create_vibration_features(sample_data, vibration_cols)
        
        # Check if features are created
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check expected columns
        expected_cols = [
            'vibration_x_rms', 'vibration_x_peak', 'vibration_x_crest_factor',
            'vibration_x_kurtosis', 'vibration_x_skewness',
            'vibration_x_dominant_freq', 'vibration_x_spectral_energy', 'vibration_x_spectral_entropy'
        ]
        
        for col in expected_cols:
            assert col in features.columns, f"Missing column: {col}"
        
        # Check data types
        assert all(features.dtypes == np.float64)
        
        # Check for NaN values
        assert not features.isnull().all().all()
    
    def test_time_series_features(self, feature_engineer, sample_data):
        """Test time-series feature creation"""
        target_cols = ['engine_temperature', 'vehicle_speed']
        features = feature_engineer.create_time_series_features(sample_data, target_cols)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check for expected features
        expected_patterns = ['trend', 'trend_strength', 'seasonal_strength', 'rolling_mean', 'rolling_std']
        for col in target_cols:
            for pattern in expected_patterns:
                matching_cols = [c for c in features.columns if col in c and pattern in c]
                assert len(matching_cols) > 0, f"No {pattern} features for {col}"
    
    def test_multisensor_correlation_features(self, feature_engineer, sample_data):
        """Test multi-sensor correlation features"""
        sensor_groups = {
            'engine': ['engine_temperature', 'engine_oil_pressure', 'engine_speed'],
            'brake': ['brake_temperature', 'brake_pressure', 'brake_pad_thickness']
        }
        
        features = feature_engineer.create_multisensor_correlation_features(sample_data, sensor_groups)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check expected correlation features
        for group in sensor_groups.keys():
            assert f'{group}_avg_correlation' in features.columns
            assert f'{group}_max_correlation' in features.columns
            assert f'{group}_correlation_volatility' in features.columns
    
    def test_health_indicator_features(self, feature_engineer, sample_data):
        """Test health indicator features"""
        component_thresholds = {
            'engine_temperature': {'normal_max': 95, 'critical_max': 110},
            'brake_temperature': {'normal_max': 200, 'critical_max': 300},
            'battery_voltage': {'normal_min': 11.5, 'normal_max': 14.5}
        }
        
        features = feature_engineer.create_health_indicator_features(sample_data, component_thresholds)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check health score and risk level features
        for component in component_thresholds.keys():
            assert f'{component}_health_score' in features.columns
            assert f'{component}_risk_level' in features.columns
            
            # Check value ranges
            assert (features[f'{component}_health_score'] >= 0).all()
            assert (features[f'{component}_health_score'] <= 100).all()
            assert (features[f'{component}_risk_level'] >= 0).all()
            assert (features[f'{component}_risk_level'] <= 1).all()
    
    def test_weather_integration_features(self, feature_engineer, sample_data):
        """Test weather integration features"""
        weather_data = sample_data[['ambient_temperature', 'humidity']].copy()
        
        features = feature_engineer.create_weather_integration_features(sample_data, weather_data)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check weather-related features
        expected_weather_features = ['temp_differential', 'temp_stress_index', 'humidity_cooling_factor']
        for feature in expected_weather_features:
            assert feature in features.columns
    
    def test_driver_behavior_features(self, feature_engineer, sample_data):
        """Test driver behavior features"""
        driver_metrics = ['engine_speed', 'vehicle_speed', 'acceleration', 'brake_pressure']
        features = feature_engineer.create_driver_behavior_features(sample_data, driver_metrics)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check driver behavior features
        for metric in driver_metrics:
            assert f'{metric}_aggressive_score' in features.columns
            assert f'{metric}_smoothness' in features.columns
        
        # Check fuel efficiency score
        assert 'fuel_efficiency_score' in features.columns
    
    def test_degradation_features(self, feature_engineer, sample_data):
        """Test degradation features"""
        component_cols = ['brake_pad_thickness', 'tire_pressure', 'oil_quality']
        features = feature_engineer.create_degradation_features(sample_data, component_cols)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        
        # Check degradation features
        for col in component_cols:
            assert f'{col}_degradation_rate' in features.columns
            assert f'{col}_degradation_accel' in features.columns
        
        # Check RUL estimate for brake pad thickness
        assert 'brake_pad_thickness_rul_estimate' in features.columns
    
    def test_fit_transform(self, feature_engineer, sample_data):
        """Test complete feature engineering pipeline"""
        features = feature_engineer.fit_transform(sample_data)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(sample_data)
        assert len(feature_engineer.feature_names) > 0
        assert all(f in features.columns for f in feature_engineer.feature_names)
        
        # Check for NaN values in final features
        nan_ratio = features.isnull().sum().sum() / (len(features) * len(features.columns))
        assert nan_ratio < 0.1  # Less than 10% NaN values
    
    def test_empty_data_handling(self, feature_engineer):
        """Test handling of empty data"""
        empty_df = pd.DataFrame()
        features = feature_engineer.create_vibration_features(empty_df)
        assert isinstance(features, pd.DataFrame)
        assert len(features) == 0
    
    def test_missing_columns_handling(self, feature_engineer, sample_data):
        """Test handling of missing columns"""
        # Test with non-existent columns
        features = feature_engineer.create_vibration_features(sample_data, ['non_existent_column'])
        assert isinstance(features, pd.DataFrame)
        assert len(features.columns) == 0  # Should return empty dataframe
    
    def test_fft_features_with_nan(self, feature_engineer):
        """Test FFT features with NaN data"""
        series = pd.Series([np.nan, np.nan, np.nan])
        fft_features = feature_engineer._extract_fft_features(series)
        
        assert fft_features['dominant_freq'] == 0
        assert fft_features['spectral_energy'] == 0
        assert fft_features['spectral_entropy'] == 0
    
    def test_configuration_options(self):
        """Test different configuration options"""
        config = {
            'vibration_analysis': False,
            'time_series_features': True,
            'correlation_analysis': False
        }
        engineer = AdvancedFeatureEngineer(config)
        assert engineer.config['vibration_analysis'] == False
        assert engineer.config['time_series_features'] == True


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
