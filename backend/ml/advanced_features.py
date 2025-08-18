"""Advanced feature engineering for predictive maintenance

This module provides advanced feature engineering capabilities including:
- Domain-specific features for vehicle maintenance
- Time-series analysis features
- Multi-sensor correlation features
- External factor integration
- Vibration analysis features
"""

import numpy as np
import pandas as pd
from scipy import signal
from scipy.fft import fft, fftfreq
from sklearn.preprocessing import StandardScaler
from typing import Dict, List, Tuple, Optional
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class AdvancedFeatureEngineer:
    """Advanced feature engineering for vehicle telemetry data"""
    
    def __init__(self, config: Dict = None):
        self.config = config or {}
        self.scaler = StandardScaler()
        self.feature_names = []
        
    def create_vibration_features(self, df: pd.DataFrame, 
                                 vibration_cols: List[str] = None) -> pd.DataFrame:
        """Create vibration analysis features
        
        Args:
            df: Input dataframe with vibration data
            vibration_cols: List of vibration sensor columns
            
        Returns:
            DataFrame with vibration features
        """
        if vibration_cols is None:
            vibration_cols = [col for col in df.columns if 'vibration' in col.lower()]
        
        features = pd.DataFrame(index=df.index)
        
        for col in vibration_cols:
            if col in df.columns:
                # Time domain features
                features[f'{col}_rms'] = self._calculate_rms(df[col])
                features[f'{col}_peak'] = df[col].abs().max()
                features[f'{col}_crest_factor'] = features[f'{col}_peak'] / features[f'{col}_rms']
                features[f'{col}_kurtosis'] = df[col].kurtosis()
                features[f'{col}_skewness'] = df[col].skew()
                
                # Frequency domain features
                fft_features = self._extract_fft_features(df[col])
                for fft_feat, value in fft_features.items():
                    features[f'{col}_{fft_feat}'] = value
        
        return features
    
    def create_time_series_features(self, df: pd.DataFrame, 
                                   target_cols: List[str],
                                   window_sizes: List[int] = None) -> pd.DataFrame:
        """Create advanced time-series features
        
        Args:
            df: Input dataframe
            target_cols: Columns to create features for
            window_sizes: List of window sizes for rolling features
            
        Returns:
            DataFrame with time-series features
        """
        if window_sizes is None:
            window_sizes = [3, 7, 14, 30]
        
        features = pd.DataFrame(index=df.index)
        
        for col in target_cols:
            if col in df.columns:
                # Trend features
                features[f'{col}_trend'] = self._calculate_trend(df[col])
                features[f'{col}_trend_strength'] = self._calculate_trend_strength(df[col])
                
                # Seasonal features
                features[f'{col}_seasonal_strength'] = self._calculate_seasonal_strength(df[col])
                
                # Rolling statistics with multiple windows
                for window in window_sizes:
                    features[f'{col}_rolling_mean_{window}'] = df[col].rolling(window=window).mean()
                    features[f'{col}_rolling_std_{window}'] = df[col].rolling(window=window).std()
                    features[f'{col}_rolling_min_{window}'] = df[col].rolling(window=window).min()
                    features[f'{col}_rolling_max_{window}'] = df[col].rolling(window=window).max()
                    
                    # Rate of change
                    features[f'{col}_roc_{window}'] = df[col].pct_change(periods=window)
        
        return features
    
    def create_multisensor_correlation_features(self, df: pd.DataFrame,
                                              sensor_groups: Dict[str, List[str]] = None) -> pd.DataFrame:
        """Create features based on correlations between sensors
        
        Args:
            df: Input dataframe
            sensor_groups: Dictionary mapping group names to sensor lists
            
        Returns:
            DataFrame with correlation features
        """
        if sensor_groups is None:
            # Default sensor groups
            sensor_groups = {
                'engine': ['engine_temperature', 'engine_oil_pressure', 'engine_speed'],
                'transmission': ['transmission_temperature', 'transmission_pressure'],
                'brake': ['brake_temperature', 'brake_pressure', 'brake_pad_thickness'],
                'battery': ['battery_voltage', 'battery_current', 'battery_temperature']
            }
        
        features = pd.DataFrame(index=df.index)
        
        for group_name, sensors in sensor_groups.items():
            available_sensors = [s for s in sensors if s in df.columns]
            if len(available_sensors) >= 2:
                # Correlation matrix features
                corr_matrix = df[available_sensors].corr()
                
                # Average correlation within group
                mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
                avg_corr = corr_matrix.where(mask).mean().mean()
                features[f'{group_name}_avg_correlation'] = avg_corr
                
                # Maximum correlation
                max_corr = corr_matrix.where(mask).max().max()
                features[f'{group_name}_max_correlation'] = max_corr
                
                # Correlation volatility (std of correlations)
                corr_std = corr_matrix.where(mask).std().std()
                features[f'{group_name}_correlation_volatility'] = corr_std
        
        return features
    
    def create_health_indicator_features(self, df: pd.DataFrame,
                                       component_thresholds: Dict[str, Dict] = None) -> pd.DataFrame:
        """Create health indicator features based on thresholds
        
        Args:
            df: Input dataframe
            component_thresholds: Dictionary with component thresholds
            
        Returns:
            DataFrame with health indicator features
        """
        if component_thresholds is None:
            # Default thresholds based on domain knowledge
            component_thresholds = {
                'engine_temperature': {'normal_max': 95, 'critical_max': 110},
                'engine_oil_pressure': {'normal_min': 20, 'critical_min': 10},
                'transmission_temperature': {'normal_max': 90, 'critical_max': 105},
                'brake_temperature': {'normal_max': 200, 'critical_max': 300},
                'battery_voltage': {'normal_min': 11.5, 'normal_max': 14.5}
            }
        
        features = pd.DataFrame(index=df.index)
        
        for component, thresholds in component_thresholds.items():
            if component in df.columns:
                # Health score (0-100)
                if 'normal_max' in thresholds:
                    health_score = 100 * (1 - (df[component] / thresholds['normal_max']).clip(0, 1))
                elif 'normal_min' in thresholds:
                    health_score = 100 * ((df[component] - thresholds['normal_min']) / thresholds['normal_min']).clip(0, 1)
                else:
                    health_score = 50  # Default
                
                features[f'{component}_health_score'] = health_score
                
                # Risk level (0-1)
                if 'critical_max' in thresholds:
                    risk_level = (df[component] / thresholds['critical_max']).clip(0, 1)
                elif 'critical_min' in thresholds:
                    risk_level = (thresholds['critical_min'] / df[component]).clip(0, 1)
                else:
                    risk_level = 0.5
                
                features[f'{component}_risk_level'] = risk_level
        
        return features
    
    def create_weather_integration_features(self, df: pd.DataFrame,
                                          weather_data: pd.DataFrame = None) -> pd.DataFrame:
        """Create features integrating weather data
        
        Args:
            df: Vehicle telemetry data
            weather_data: Weather data with temperature, humidity, etc.
            
        Returns:
            DataFrame with weather-integrated features
        """
        features = pd.DataFrame(index=df.index)
        
        if weather_data is not None:
            # Merge weather data
            merged_df = df.join(weather_data, how='left')
            
            # Temperature interaction features
            if 'ambient_temperature' in merged_df.columns and 'engine_temperature' in merged_df.columns:
                features['temp_differential'] = (
                    merged_df['engine_temperature'] - merged_df['ambient_temperature']
                )
                features['temp_stress_index'] = (
                    features['temp_differential'] / merged_df['ambient_temperature']
                )
            
            # Humidity impact on cooling
            if 'humidity' in merged_df.columns and 'coolant_temperature' in merged_df.columns:
                features['humidity_cooling_factor'] = (
                    merged_df['coolant_temperature'] * (1 + merged_df['humidity'] / 100)
                )
        
        return features
    
    def create_driver_behavior_features(self, df: pd.DataFrame,
                                      driver_metrics: List[str] = None) -> pd.DataFrame:
        """Create features based on driver behavior patterns
        
        Args:
            df: Input dataframe
            driver_metrics: List of metrics to analyze driver behavior
            
        Returns:
            DataFrame with driver behavior features
        """
        if driver_metrics is None:
            driver_metrics = ['engine_speed', 'vehicle_speed', 'acceleration', 'brake_pressure']
        
        features = pd.DataFrame(index=df.index)
        
        for metric in driver_metrics:
            if metric in df.columns:
                # Aggressive driving indicators
                features[f'{metric}_aggressive_score'] = (
                    (df[metric] > df[metric].quantile(0.9)).astype(int)
                )
                
                # Smoothness indicators
                features[f'{metric}_smoothness'] = 1 / (1 + df[metric].diff().abs())
                
                # Efficiency indicators
                if metric == 'engine_speed':
                    features['fuel_efficiency_score'] = (
                        df['vehicle_speed'] / df[metric].replace(0, np.nan)
                    ).fillna(0)
        
        return features
    
    def create_degradation_features(self, df: pd.DataFrame,
                                  component_cols: List[str] = None,
                                  time_col: str = 'timestamp') -> pd.DataFrame:
        """Create features indicating component degradation
        
        Args:
            df: Input dataframe
            component_cols: Components to analyze for degradation
            time_col: Time column for degradation calculation
            
        Returns:
            DataFrame with degradation features
        """
        if component_cols is None:
            component_cols = ['brake_pad_thickness', 'tire_pressure', 'oil_quality']
        
        features = pd.DataFrame(index=df.index)
        
        for col in component_cols:
            if col in df.columns:
                # Degradation rate
                features[f'{col}_degradation_rate'] = (
                    df[col].diff() / df[time_col].diff().dt.total_seconds()
                )
                
                # Remaining useful life estimate
                if col == 'brake_pad_thickness':
                    min_thickness = 3.0  # mm
                    features[f'{col}_rul_estimate'] = (
                        (df[col] - min_thickness) / 
                        features[f'{col}_degradation_rate'].abs().replace(0, np.nan)
                    ).fillna(np.inf)
                
                # Degradation acceleration
                features[f'{col}_degradation_accel'] = (
                    features[f'{col}_degradation_rate'].diff()
                )
        
        return features
    
    def _calculate_rms(self, series: pd.Series) -> float:
        """Calculate Root Mean Square of a series"""
        return np.sqrt(np.mean(series**2))
    
    def _extract_fft_features(self, series: pd.Series) -> Dict[str, float]:
        """Extract FFT-based features from time series"""
        # Remove NaN values
        clean_series = series.dropna()
        if len(clean_series) == 0:
            return {'dominant_freq': 0, 'spectral_energy': 0, 'spectral_entropy': 0}
        
        # FFT
        fft_vals = fft(clean_series.values)
        fft_freq = fftfreq(len(clean_series), d=1.0)
        
        # Magnitude
        magnitude = np.abs(fft_vals)
        
        # Dominant frequency
        dominant_idx = np.argmax(magnitude[1:]) + 1
        dominant_freq = abs(fft_freq[dominant_idx])
        
        # Spectral energy
        spectral_energy = np.sum(magnitude**2)
        
        # Spectral entropy
        power = magnitude**2
        if np.sum(power) > 0:
            power_norm = power / np.sum(power)
            spectral_entropy = -np.sum(power_norm * np.log2(power_norm + 1e-10))
        else:
            spectral_entropy = 0
        
        return {
            'dominant_freq': dominant_freq,
            'spectral_energy': spectral_energy,
            'spectral_entropy': spectral_entropy
        }
    
    def _calculate_trend(self, series: pd.Series) -> float:
        """Calculate trend in time series"""
        if len(series) < 2:
            return 0.0
        
        x = np.arange(len(series))
        coeffs = np.polyfit(x, series.values, 1)
        return coeffs[0]
    
    def _calculate_trend_strength(self, series: pd.Series) -> float:
        """Calculate strength of trend in time series"""
        if len(series) < 2:
            return 0.0
        
        trend = self._calculate_trend(series)
        detrended = series - trend * np.arange(len(series))
        trend_strength = 1 - np.var(detrended) / np.var(series)
        return max(0, trend_strength)
    
    def _calculate_seasonal_strength(self, series: pd.Series) -> float:
        """Calculate strength of seasonality in time series"""
        if len(series) < 4:
            return 0.0
        
        # Simple seasonal strength calculation
        # In practice, you might use STL decomposition
        rolling_mean = series.rolling(window=4).mean()
        seasonal = series - rolling_mean
        seasonal_strength = 1 - np.var(seasonal.dropna()) / np.var(series)
        return max(0, seasonal_strength)
    
    def get_feature_names(self) -> List[str]:
        """Return list of feature names created by this engineer"""
        return self.feature_names
    
    def fit_transform(self, df: pd.DataFrame, 
                     target_col: str = None,
                     include_all: bool = True) -> pd.DataFrame:
        """Fit and transform the data
        
        Args:
            df: Input dataframe
            target_col: Target column for supervised feature selection
            include_all: Whether to include all feature types
            
        Returns:
            DataFrame with all engineered features
        """
        all_features = []
        
        # Vibration features
        vibration_features = self.create_vibration_features(df)
        all_features.append(vibration_features)
        
        # Time series features
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        ts_features = self.create_time_series_features(df, numeric_cols)
        all_features.append(ts_features)
        
        # Multi-sensor correlation features
        correlation_features = self.create_multisensor_correlation_features(df)
        all_features.append(correlation_features)
        
        # Health indicator features
        health_features = self.create_health_indicator_features(df)
        all_features.append(health_features)
        
        # Driver behavior features
        behavior_features = self.create_driver_behavior_features(df)
        all_features.append(behavior_features)
        
        # Degradation features
        degradation_features = self.create_degradation_features(df)
        all_features.append(degradation_features)
        
        # Combine all features
        final_features = pd.concat(all_features, axis=1)
        
        # Update feature names
        self.feature_names = list(final_features.columns)
        
        return final_features
