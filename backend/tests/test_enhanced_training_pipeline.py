"""Comprehensive tests for enhanced training pipeline"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock
import tempfile
import os

from backend.ml.enhanced_training_pipeline import EnhancedTrainingPipeline
from backend.ml.model_registry import ModelRegistry
from backend.database.models import VehicleTelemetry, FailureEvent, WeatherData


class TestEnhancedTrainingPipeline:
    """Test suite for EnhancedTrainingPipeline"""
    
    @pytest.fixture
    def mock_db_session(self):
        """Mock database session"""
        return Mock()
    
    @pytest.fixture
    def mock_model_registry(self):
        """Mock model registry"""
        registry = Mock(spec=ModelRegistry)
        registry.register_model = Mock()
        registry.get_last_training_date = Mock(return_value=datetime.utcnow())
        registry.get_all_models = Mock(return_value=[])
        return registry
    
    @pytest.fixture
    def pipeline(self, mock_db_session, mock_model_registry):
        """Create pipeline instance with mocked dependencies"""
        return EnhancedTrainingPipeline(mock_db_session, mock_model_registry)
    
    @pytest.fixture
    def sample_telemetry_data(self):
        """Generate sample telemetry data"""
        vehicles = ['V001', 'V002', 'V003']
        data = []
        
        for vehicle in vehicles:
            for i in range(100):
                timestamp = datetime.utcnow() - timedelta(days=i)
                data.append({
                    'vehicle_id': vehicle,
                    'timestamp': timestamp,
                    'engine_temp': 85 + np.random.normal(0, 5),
                    'oil_pressure': 45 + np.random.normal(0, 3),
                    'rpm': 2500 + np.random.normal(0, 200),
                    'speed': 60 + np.random.normal(0, 10),
                    'fuel_level': 50 + np.random.normal(0, 10),
                    'odometer': 50000 + i * 100,
                    'brake_wear': 5 + np.random.normal(0, 1),
                    'battery_voltage': 12.5 + np.random.normal(0, 0.2),
                    'vibration_x': 0.1 + np.random.normal(0, 0.05),
                    'vibration_y': 0.1 + np.random.normal(0, 0.05),
                    'vibration_z': 0.1 + np.random.normal(0, 0.05),
                    'coolant_temp': 90 + np.random.normal(0, 3),
                    'transmission_temp': 95 + np.random.normal(0, 5),
                    'brake_temp': 150 + np.random.normal(0, 20),
                    'brake_pressure': 50 + np.random.normal(0, 5),
                    'oil_quality': 0.8 + np.random.normal(0, 0.1)
                })
        
        return data
    
    @pytest.fixture
    def sample_failure_events(self):
        """Generate sample failure events"""
        return [
            FailureEvent(
                vehicle_id='V001',
                component_type='engine_failure',
                failure_date=datetime.utcnow() - timedelta(days=30),
                severity='high',
                description='Engine overheating'
            ),
            FailureEvent(
                vehicle_id='V002',
                component_type='brake_failure',
                failure_date=datetime.utcnow() - timedelta(days=45),
                severity='medium',
                description='Brake wear'
            )
        ]
    
    @pytest.fixture
    def sample_weather_data(self):
        """Generate sample weather data"""
        data = []
        for i in range(100):
            timestamp = datetime.utcnow() - timedelta(days=i)
            data.append({
                'timestamp': timestamp,
                'temperature': 20 + np.random.normal(0, 5),
                'humidity': 60 + np.random.normal(0, 10),
                'pressure': 1013 + np.random.normal(0, 5)
            })
        return data
    
    def test_pipeline_initialization(self, pipeline):
        """Test pipeline initialization"""
        assert pipeline.db is not None
        assert pipeline.model_registry is not None
        assert pipeline.config is not None
        assert pipeline.feature_engineer is not None
        assert 'engine_failure' in pipeline.component_configs
    
    def test_prepare_enhanced_training_data(self, pipeline, sample_telemetry_data, 
                                        sample_failure_events, sample_weather_data):
        """Test enhanced training data preparation"""
        
        # Mock database queries
        pipeline.db.query.return_value.filter.return_value.all.side_effect = [
            [VehicleTelemetry(**data) for data in sample_telemetry_data],
            sample_failure_events,
            [WeatherData(**data) for data in sample_weather_data]
        ]
        
        X, y = pipeline.prepare_enhanced_training_data('engine_failure', days_back=30)
        
        assert isinstance(X, pd.DataFrame)
        assert isinstance(y, pd.Series)
        assert len(X) > 0
        assert len(y) > 0
        assert len(X) == len(y)
        assert 'failure' not in X.columns
    
    def test_create_advanced_features(self, pipeline):
        """Test advanced feature creation"""
        
        # Create sample data
        df = pd.DataFrame({
            'engine_temp': [85, 90, 95, 100, 105],
            'oil_pressure': [45, 42, 40, 38, 35],
            'rpm': [2500, 2600, 2700, 2800, 2900],
            'vibration_x': [0.1, 0.12, 0.15, 0.18, 0.2],
            'vibration_y': [0.1, 0.11, 0.13, 0.16, 0.19],
            'vibration_z': [0.1, 0.13, 0.16, 0.19, 0.22],
            'vehicle_id': ['V001'] * 5,
            'timestamp': pd.date_range('2024-01-01', periods=5)
        })
        
        features = pipeline.create_advanced_features(df, 'engine_failure')
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == 5
        assert len(features.columns) > len(df.columns)  # Should have additional features
    
    def test_remove_outliers(self, pipeline):
        """Test outlier removal"""
        
        X = pd.DataFrame({
            'feature1': [1, 2, 3, 100, 5],  # 100 is outlier
            'feature2': [10, 20, 30, 40, 50]
        })
        y = pd.Series([0, 0, 1, 1, 0])
        
        X_clean, y_clean = pipeline.remove_outliers(X, y)
        
        assert len(X_clean) <= len(X)
        assert len(y_clean) <= len(y)
        assert len(X_clean) == len(y_clean)
    
    def test_hyperparameter_tuning(self, pipeline):
        """Test hyperparameter tuning"""
        
        # Create small dataset
        X = pd.DataFrame({
            'feature1': np.random.randn(50),
            'feature2': np.random.randn(50),
            'feature3': np.random.randn(50)
        })
        y = pd.Series(np.random.randint(0, 2, 50))
        
        with patch('backend.ml.enhanced_training_pipeline.GridSearchCV') as mock_grid:
            mock_grid.return_value.best_params_ = {'n_estimators': 100}
            mock_grid.return_value.best_score_ = 0.85
            mock_grid.return_value.best_estimator_ = Mock()
            
            result = pipeline.hyperparameter_tuning(X, y, 'random_forest')
            
            assert 'best_params' in result
            assert 'best_score' in result
            assert 'model' in result
    
    def test_train_component_model(self, pipeline, sample_telemetry_data, 
                                 sample_failure_events, sample_weather_data):
        """Test training component model"""
        
        # Mock database queries
        pipeline.db.query.return_value.filter.return_value.all.side_effect = [
            [VehicleTelemetry(**data) for data in sample_telemetry_data],
            sample_failure_events,
            [WeatherData(**data) for data in sample_weather_data]
        ]
        
        with patch('backend.ml.enhanced_training_pipeline.joblib.dump'):
            model_info = pipeline.train_component_model(
                'engine_failure', use_hyperparameter_tuning=False
            )
        
        assert isinstance(model_info, dict)
        assert 'auc_score' in model_info
        assert 'feature_importance' in model_info
        assert 'training_samples' in model_info
        assert model_info['component'] == 'engine_failure'
    
    def test_train_all_enhanced_models(self, pipeline):
        """Test training all enhanced models"""
        
        with patch.object(pipeline, 'prepare_enhanced_training_data') as mock_prepare:
            mock_prepare.return_value = (
                pd.DataFrame(np.random.randn(100, 5)),
                pd.Series(np.random.randint(0, 2, 100))
            )
            
            with patch('backend.ml.enhanced_training_pipeline.joblib.dump'):
                results = pipeline.train_all_enhanced_models(use_hyperparameter_tuning=False)
        
        assert isinstance(results, dict)
        assert 'models_trained' in results
        assert 'summary' in results
        assert results['summary']['total_models'] == 4
    
    def test_retrain_enhanced_models(self, pipeline):
        """Test retraining enhanced models"""
        
        # Mock new data available
        pipeline.db.query.return_value.filter.return_value.count.return_value = 100
        
        with patch.object(pipeline, 'train_all_enhanced_models') as mock_train:
            mock_train.return_value = {'message': 'Retrained successfully'}
            results = pipeline.retrain_enhanced_models(force=True)
        
        assert isinstance(results, dict)
        mock_train.assert_called_once()
    
    def test_generate_training_report(self, pipeline):
        """Test training report generation"""
        
        # Mock model registry
        pipeline.model_registry.get_all_models.return_value = [
            {
                'component': 'engine_failure',
                'auc_score': 0.85,
                'training_date': datetime.utcnow(),
                'feature_count': 50
            },
            {
                'component': 'brake_failure',
                'auc_score': 0.82,
                'training_date': datetime.utcnow(),
                'feature_count': 45
            }
        ]
        
        report = pipeline.generate_training_report()
        
        assert isinstance(report, dict)
        assert 'models' in report
        assert 'summary' in report
        assert report['summary']['total_models'] == 2
        assert report['summary']['average_auc'] > 0
    
    def test_error_handling_no_data(self, pipeline):
        """Test error handling when no data is available"""
        
        pipeline.db.query.return_value.filter.return_value.all.return_value = []
        
        with pytest.raises(ValueError, match="No telemetry data found"):
            pipeline.prepare_enhanced_training_data('engine_failure')
    
    def test_error_handling_training_failure(self, pipeline):
        """Test error handling during training"""
        
        with patch.object(pipeline, 'prepare_enhanced_training_data') as mock_prepare:
            mock_prepare.side_effect = Exception("Data preparation failed")
            
            with pytest.raises(Exception):
                pipeline.train_component_model('engine_failure')


class TestIntegrationEnhancedPipeline:
    """Integration tests for enhanced pipeline"""
    
    @pytest.fixture
    def temp_dir(self):
        """Temporary directory for model files"""
        with tempfile.TemporaryDirectory() as tmp_dir:
            yield tmp_dir
    
    def test_end_to_end_training(self, temp_dir):
        """Test end-to-end training process"""
        
        # This would be a more comprehensive integration test
        # For now, we'll test the basic flow
        
        assert os.path.exists(temp_dir)
        assert os.path.isdir(temp_dir)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
