"""Advanced data preprocessing for enhanced training pipeline"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Optional, Any
from sklearn.preprocessing import StandardScaler, RobustScaler, LabelEncoder
from sklearn.impute import KNNImputer, SimpleImputer
from sklearn.feature_selection import SelectKBest, f_classif, mutual_info_classif
from sklearn.decomposition import PCA
from imblearn.over_sampling import SMOTE, ADASYN
from imblearn.under_sampling import RandomUnderSampler
import logging
from scipy import stats
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class AdvancedDataPreprocessor:
    """Advanced data preprocessing with feature engineering and quality checks"""
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.scalers = {}
        self.encoders = {}
        self.imputers = {}
        self.feature_selectors = {}
        self.pca_models = {}
        
    def preprocess_data(self, df: pd.DataFrame, target_column: str) -> Tuple[pd.DataFrame, pd.Series]:
        """Complete preprocessing pipeline"""
        logger.info("Starting advanced data preprocessing")
        
        # Create a copy to avoid modifying original data
        df = df.copy()
        
        # Step 1: Data quality assessment
        quality_report = self._assess_data_quality(df)
        logger.info(f"Data quality report: {quality_report}")
        
        # Step 2: Handle missing values
        df = self._handle_missing_values(df)
        
        # Step 3: Handle outliers
        df = self._handle_outliers(df)
        
        # Step 4: Feature engineering
        df = self._engineer_features(df)
        
        # Step 5: Encode categorical variables
        df = self._encode_categorical(df)
        
        # Step 6: Scale numerical features
        df = self._scale_features(df)
        
        # Step 7: Feature selection
        df = self._select_features(df, target_column)
        
        # Step 8: Handle class imbalance
        X, y = self._handle_class_imbalance(df, target_column)
        
        logger.info("Data preprocessing completed successfully")
        return X, y
    
    def _assess_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive data quality assessment"""
        report = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'missing_values': df.isnull().sum().to_dict(),
            'missing_percentage': (df.isnull().sum() / len(df) * 100).to_dict(),
            'duplicates': df.duplicated().sum(),
            'data_types': df.dtypes.to_dict(),
            'numeric_columns': df.select_dtypes(include=[np.number]).columns.tolist(),
            'categorical_columns': df.select_dtypes(include=['object']).columns.tolist(),
            'memory_usage': df.memory_usage(deep=True).sum() / 1024**2,  # MB
            'outliers': self._detect_outliers(df),
            'skewness': df.select_dtypes(include=[np.number]).skew().to_dict(),
            'kurtosis': df.select_dtypes(include=[np.number]).kurtosis().to_dict()
        }
        
        return report
    
    def _detect_outliers(self, df: pd.DataFrame) -> Dict[str, int]:
        """Detect outliers using IQR method"""
        outliers = {}
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            Q1 = df[col].quantile(0.25)
            Q3 = df[col].quantile(0.75)
            IQR = Q3 - Q1
            lower_bound = Q1 - 1.5 * IQR
            upper_bound = Q3 + 1.5 * IQR
            
            outlier_count = ((df[col] < lower_bound) | (df[col] > upper_bound)).sum()
            outliers[col] = outlier_count
        
        return outliers
    
    def _handle_missing_values(self, df: pd.DataFrame) -> pd.DataFrame:
        """Advanced missing value imputation"""
        logger.info("Handling missing values")
        
        missing_threshold = self.config.get('missing_value_threshold', 0.1)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        # Drop columns with too many missing values
        missing_ratio = df.isnull().sum() / len(df)
        cols_to_drop = missing_ratio[missing_ratio > missing_threshold].index
        if len(cols_to_drop) > 0:
            logger.warning(f"Dropping columns with >{missing_threshold*100}% missing: {cols_to_drop.tolist()}")
            df = df.drop(columns=cols_to_drop)
        
        # Impute numeric columns
        if len(numeric_cols) > 0:
            numeric_cols = [col for col in numeric_cols if col in df.columns]
            if len(numeric_cols) > 0:
                imputer = KNNImputer(n_neighbors=5)
                df[numeric_cols] = imputer.fit_transform(df[numeric_cols])
                self.imputers['numeric'] = imputer
        
        # Impute categorical columns
        if len(categorical_cols) > 0:
            categorical_cols = [col for col in categorical_cols if col in df.columns]
            if len(categorical_cols) > 0:
                for col in categorical_cols:
                    imputer = SimpleImputer(strategy='most_frequent')
                    df[col] = imputer.fit_transform(df[[col]]).ravel()
                    self.imputers[f'categorical_{col}'] = imputer
        
        return df
    
    def _handle_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Handle outliers using various methods"""
        logger.info("Handling outliers")
        
        outlier_threshold = self.config.get('outlier_threshold', 3.0)
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            # Winsorization
            lower_limit = df[col].quantile(0.01)
            upper_limit = df[col].quantile(0.99)
            df[col] = df[col].clip(lower=lower_limit, upper=upper_limit)
            
            # Z-score based outlier removal
            z_scores = np.abs(stats.zscore(df[col]))
            outlier_mask = z_scores > outlier_threshold
            if outlier_mask.sum() > 0:
                logger.info(f"Found {outlier_mask.sum()} outliers in {col}")
                # Replace outliers with median
                median_val = df[col].median()
                df.loc[outlier_mask, col] = median_val
        
        return df
    
    def _engineer_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Advanced feature engineering"""
        logger.info("Engineering features")
        
        feature_config = self.config.get('feature_config', {})
        
        # Rolling statistics
        if 'rolling_windows' in feature_config:
            df = self._add_rolling_features(df, feature_config['rolling_windows'])
        
        # Lag features
        if 'lag_features' in feature_config:
            df = self._add_lag_features(df, feature_config['lag_features'])
        
        # Ratio features
        if 'ratio_features' in feature_config:
            df = self._add_ratio_features(df, feature_config['ratio_features'])
        
        # Interaction features
        if 'interaction_features' in feature_config:
            df = self._add_interaction_features(df, feature_config['interaction_features'])
        
        # Threshold features
        if 'threshold_features' in feature_config:
            df = self._add_threshold_features(df, feature_config['threshold_features'])
        
        # Statistical features
        if 'statistical_features' in feature_config:
            df = self._add_statistical_features(df, feature_config['statistical_features'])
        
        return df
    
    def _add_rolling_features(self, df: pd.DataFrame, windows: List[int]) -> pd.DataFrame:
        """Add rolling window features"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            for window in windows:
                df[f'{col}_rolling_mean_{window}'] = df[col].rolling(window=window, min_periods=1).mean()
                df[f'{col}_rolling_std_{window}'] = df[col].rolling(window=window, min_periods=1).std()
                df[f'{col}_rolling_max_{window}'] = df[col].rolling(window=window, min_periods=1).max()
                df[f'{col}_rolling_min_{window}'] = df[col].rolling(window=window, min_periods=1).min()
        
        return df
    
    def _add_lag_features(self, df: pd.DataFrame, lags: List[int]) -> pd.DataFrame:
        """Add lag features"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in numeric_cols:
            for lag in lags:
                df[f'{col}_lag_{lag}'] = df[col].shift(lag)
        
        return df
    
    def _add_ratio_features(self, df: pd.DataFrame, ratios: List[str]) -> pd.DataFrame:
        """Add ratio features"""
        for ratio in ratios:
            try:
                numerator, denominator = ratio.split('/')
                if numerator in df.columns and denominator in df.columns:
                    df[f'ratio_{numerator}_{denominator}'] = df[numerator] / (df[denominator] + 1e-8)
            except Exception as e:
                logger.warning(f"Error creating ratio feature {ratio}: {e}")
        
        return df
    
    def _add_interaction_features(self, df: pd.DataFrame, interactions: List[str]) -> pd.DataFrame:
        """Add interaction features"""
        for interaction in interactions:
            try:
                # Parse interaction (e.g., "engine_temp * rpm")
                parts = interaction.split('*')
                if len(parts) == 2:
                    col1, col2 = parts[0].strip(), parts[1].strip()
                    if col1 in df.columns and col2 in df.columns:
                        df[f'interaction_{col1}_{col2}'] = df[col1] * df[col2]
            except Exception as e:
                logger.warning(f"Error creating interaction feature {interaction}: {e}")
        
        return df
    
    def _add_threshold_features(self, df: pd.DataFrame, thresholds: Dict[str, List[float]]) -> pd.DataFrame:
        """Add threshold-based features"""
        for col, threshold_values in thresholds.items():
            if col in df.columns:
                for threshold in threshold_values:
                    df[f'{col}_above_{threshold}'] = (df[col] > threshold).astype(int)
        
        return df
    
    def _add_statistical_features(self, df: pd.DataFrame, stats: List[str]) -> pd.DataFrame:
        """Add statistical features across columns"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for stat in stats:
            if stat == 'mean':
                df['row_mean'] = df[numeric_cols].mean(axis=1)
            elif stat == 'std':
                df['row_std'] = df[numeric_cols].std(axis=1)
            elif stat == 'min':
                df['row_min'] = df[numeric_cols].min(axis=1)
            elif stat == 'max':
                df['row_max'] = df[numeric_cols].max(axis=1)
            elif stat == 'skew':
                df['row_skew'] = df[numeric_cols].skew(axis=1)
            elif stat == 'kurtosis':
                df['row_kurtosis'] = df[numeric_cols].kurtosis(axis=1)
        
        return df
    
    def _encode_categorical(self, df: pd.DataFrame) -> pd.DataFrame:
        """Encode categorical variables"""
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.encoders[col] = le
        
        return df
    
    def _scale_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Scale numerical features"""
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        if len(numeric_cols) > 0:
            scaler = RobustScaler()
            df[numeric_cols] = scaler.fit_transform(df[numeric_cols])
            self.scalers['numeric'] = scaler
        
        return df
    
    def _select_features(self, df: pd.DataFrame, target_column: str) -> pd.DataFrame:
        """Select most important features"""
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Select top features based on mutual information
        selector = SelectKBest(score_func=mutual_info_classif, k=min(50, len(X.columns)))
        X_selected = selector.fit_transform(X, y)
        selected_features = X.columns[selector.get_support()].tolist()
        
        self.feature_selectors['mutual_info'] = selector
        
        # Add target column back
        selected_features.append(target_column)
        
        return df[selected_features]
    
    def _handle_class_imbalance(self, df: pd.DataFrame, target_column: str) -> Tuple[pd.DataFrame, pd.Series]:
        """Handle class imbalance using SMOTE"""
        X = df.drop(columns=[target_column])
        y = df[target_column]
        
        # Check class distribution
        class_counts = y.value_counts()
        logger.info(f"Original class distribution: {class_counts.to_dict()}")
        
        # Apply SMOTE if imbalance detected
        min_samples = self.config.get('min_samples_per_class', 50)
        if any(class_counts < min_samples):
            logger.warning("Class imbalance detected, applying SMOTE")
            smote = SMOTE(random_state=42)
            X_resampled, y_resampled = smote.fit_resample(X, y)
            
            logger.info(f"Resampled class distribution: {pd.Series(y_resampled).value_counts().to_dict()}")
            return X_resampled, y_resampled
        
        return X, y
    
    def get_feature_importance(self, X: pd.DataFrame, y: pd.Series, model_type: str = 'random_forest') -> pd.DataFrame:
        """Get feature importance scores"""
        from sklearn.ensemble import RandomForestClassifier
        
        model = RandomForestClassifier(n_estimators=100, random_state=42)
        model.fit(X, y)
        
        importance_df = pd.DataFrame({
            'feature': X.columns,
            'importance': model.feature_importances_
        }).sort_values('importance', ascending=False)
        
        return importance_df
    
    def save_preprocessing_artifacts(self, filepath: str):
        """Save preprocessing artifacts for later use"""
        import joblib
        
        artifacts = {
            'scalers': self.scalers,
            'encoders': self.encoders,
            'imputers': self.imputers,
            'feature_selectors': self.feature_selectors,
            'pca_models': self.pca_models,
            'config': self.config
        }
        
        joblib.dump(artifacts, filepath)
        logger.info(f"Preprocessing artifacts saved to {filepath}")
    
    def load_preprocessing_artifacts(self, filepath: str):
        """Load preprocessing artifacts"""
        import joblib
        
        artifacts = joblib.load(filepath)
        self.scalers = artifacts['scalers']
        self.encoders = artifacts['encoders']
        self.imputers = artifacts['imputers']
        self.feature_selectors = artifacts['feature_selectors']
        self.pca_models = artifacts['pca_models']
        self.config = artifacts['config']
        
        logger.info(f"Preprocessing artifacts loaded from {filepath}")
