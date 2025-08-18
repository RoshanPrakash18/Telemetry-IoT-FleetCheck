"""Comprehensive tests for the model registry functionality"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
import tempfile
import os
from pathlib import Path
import json
from unittest.mock import Mock, patch, MagicMock

from sklearn.ensemble import RandomForestClassifier
import joblib
import mlflow

from backend.ml.model_registry import ModelRegistry


@pytest.fixture
def temp_registry():
    """Create a temporary registry for testing"""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Use local file-based MLflow tracking for testing
        mlflow_temp_dir = Path(temp_dir) / "mlflow"
        mlflow_temp_dir.mkdir(exist_ok=True)
        
        registry = ModelRegistry(
            mlflow_uri=f"file://{mlflow_temp_dir}",
            registry_path=temp_dir
        )
        yield registry


@pytest.fixture
def sample_model_info():
    """Create sample model information for testing"""
    return {
        "model_type": "RandomForestClassifier",
        "auc_score": 0.95,
        "accuracy": 0.92,
        "precision": 0.91,
        "recall": 0.93,
        "f1_score": 0.92,
        "features": ["engine_temperature", "vibration_level", "oil_pressure", "fuel_consumption"],
        "training_date": datetime.utcnow(),
        "feature_importance": {
            "engine_temperature": 0.4,
            "vibration_level": 0.3,
            "oil_pressure": 0.2,
            "fuel_consumption": 0.1
        },
        "hyperparameters": {
            "n_estimators": 100,
            "max_depth": 10,
            "min_samples_split": 5
        }
    }


@pytest.fixture
def trained_model():
    """Create a trained model for testing"""
    # Create synthetic training data
    X = np.random.rand(100, 4)
    y = np.random.randint(0, 2, 100)
    
    model = RandomForestClassifier(n_estimators=10, random_state=42)
    model.fit(X, y)
    
    return model


class TestModelRegistryInitialization:
    """Test ModelRegistry initialization and setup"""
    
    def test_initialization(self, temp_registry):
        """Test registry initialization with default parameters"""
        # The URI should be a file:// URI since we're using local file-based tracking
        assert temp_registry.mlflow_uri.startswith("file://")
        assert temp_registry.registry_path.exists()
        assert temp_registry.registry_path.is_dir()
    
    def test_custom_paths(self):
        """Test registry initialization with custom paths"""
        with tempfile.TemporaryDirectory() as temp_dir:
            custom_path = Path(temp_dir) / "custom_models"
            mlflow_temp_dir = Path(temp_dir) / "mlflow"
            mlflow_temp_dir.mkdir(exist_ok=True)
            
            registry = ModelRegistry(
                mlflow_uri=f"file://{mlflow_temp_dir}",
                registry_path=str(custom_path)
            )
            assert registry.mlflow_uri == f"file://{mlflow_temp_dir}"
            assert registry.registry_path == custom_path
            assert custom_path.exists()
    
    def test_setup_experiments(self, temp_registry):
        """Test that experiments are properly set up"""
        # This test would require actual MLflow connection
        # We'll test that the method exists and doesn't crash
        assert hasattr(temp_registry, '_setup_experiments')
        temp_registry._setup_experiments()  # Should not raise


class TestModelRegistration:
    """Test model registration functionality"""
    
    def test_register_model_success(self, temp_registry, sample_model_info, trained_model):
        """Test successful model registration"""
        # Save model to file
        model_path = temp_registry.registry_path / "test_model.pkl"
        joblib.dump(trained_model, model_path)
        sample_model_info["model_path"] = str(model_path)
        
        with patch('mlflow.start_run') as mock_start_run, \
             patch('mlflow.log_params') as mock_log_params, \
             patch('mlflow.log_metrics') as mock_log_metrics, \
             patch('mlflow.sklearn.log_model') as mock_log_model, \
             patch('mlflow.active_run') as mock_active_run:
            
            mock_run = Mock()
            mock_run.info.run_id = "test-run-id-123"
            mock_active_run.return_value = mock_run
            mock_start_run.return_value.__enter__ = Mock(return_value=mock_run)
            mock_start_run.return_value.__exit__ = Mock(return_value=None)
            
            run_id = temp_registry.register_model("test_component", sample_model_info)
            
            assert run_id == "test-run-id-123"
            mock_log_params.assert_called()
            mock_log_metrics.assert_called()
            mock_log_model.assert_called()
    
    def test_register_model_without_model_path(self, temp_registry, sample_model_info):
        """Test model registration without model file"""
        sample_model_info.pop("model_path", None)
        
        with patch('mlflow.start_run') as mock_start_run, \
             patch('mlflow.active_run') as mock_active_run:
            
            mock_run = Mock()
            mock_run.info.run_id = "test-run-id-456"
            mock_active_run.return_value = mock_run
            mock_start_run.return_value.__enter__ = Mock(return_value=mock_run)
            mock_start_run.return_value.__exit__ = Mock(return_value=None)
            
            run_id = temp_registry.register_model("test_component", sample_model_info)
            assert run_id == "test-run-id-456"
    
    def test_register_model_metadata_creation(self, temp_registry, sample_model_info, trained_model):
        """Test that metadata file is created during registration"""
        model_path = temp_registry.registry_path / "test_model.pkl"
        joblib.dump(trained_model, model_path)
        sample_model_info["model_path"] = str(model_path)
        
        with patch('mlflow.start_run'), \
             patch('mlflow.log_params'), \
             patch('mlflow.log_metrics'), \
             patch('mlflow.sklearn.log_model'), \
             patch('mlflow.active_run') as mock_active_run:
            
            mock_run = Mock()
            mock_run.info.run_id = "test-run-id-789"
            mock_active_run.return_value = mock_run
            
            temp_registry.register_model("test_component", sample_model_info)
            
            metadata_path = temp_registry.registry_path / "test_component_metadata.json"
            assert metadata_path.exists()
            
            with open(metadata_path) as f:
                metadata = json.load(f)
                assert metadata["component"] == "test_component"
                assert metadata["model_type"] == "RandomForestClassifier"
                assert "features" in metadata
                assert "feature_importance" in metadata
    
    def test_register_model_with_feature_importance_csv(self, temp_registry, sample_model_info, trained_model):
        """Test that feature importance CSV is created and logged"""
        model_path = temp_registry.registry_path / "test_model.pkl"
        joblib.dump(trained_model, model_path)
        sample_model_info["model_path"] = str(model_path)
        
        with patch('mlflow.start_run'), \
             patch('mlflow.log_params'), \
             patch('mlflow.log_metrics'), \
             patch('mlflow.sklearn.log_model'), \
             patch('mlflow.log_artifact') as mock_log_artifact, \
             patch('mlflow.active_run') as mock_active_run:
            
            mock_run = Mock()
            mock_run.info.run_id = "test-run-id-101"
            mock_active_run.return_value = mock_run
            
            temp_registry.register_model("test_component", sample_model_info)
            
            # Check that log_artifact was called for feature importance
            mock_log_artifact.assert_called()
            call_args = mock_log_artifact.call_args[0]
            assert "feature_importance_test_component.csv" in call_args[0]


class TestModelRetrieval:
    """Test model retrieval functionality"""
    
    def test_get_latest_model_not_found(self, temp_registry):
        """Test getting latest model when none exists"""
        result = temp_registry.get_latest_model("nonexistent_component")
        assert result is None
    
    def test_get_latest_model_with_exception(self, temp_registry):
        """Test handling of exceptions in get_latest_model"""
        with patch('backend.ml.model_registry.mlflow.tracking.MlflowClient') as mock_client:
            mock_client_instance = Mock()
            mock_client_instance.get_latest_versions.side_effect = Exception("MLflow connection error")
            mock_client.return_value = mock_client_instance
            
            result = temp_registry.get_latest_model("test_component")
            assert result is None
    
    def test_get_latest_model_success(self, temp_registry, sample_model_info, trained_model):
        """Test successful retrieval of latest model"""
        # Setup metadata file
        metadata_path = temp_registry.registry_path / "test_component_metadata.json"
        metadata = {
            "component": "test_component",
            "model_type": sample_model_info["model_type"],
            "auc_score": sample_model_info["auc_score"],
            "features": sample_model_info["features"],
            "training_date": sample_model_info["training_date"].isoformat()
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        with patch('backend.ml.model_registry.mlflow.tracking.MlflowClient') as mock_client, \
             patch('backend.ml.model_registry.mlflow.sklearn.load_model') as mock_load_model:
            
            mock_client_instance = Mock()
            mock_version = Mock()
            mock_version.version = "2"
            mock_client_instance.get_latest_versions.return_value = [mock_version]
            mock_client.return_value = mock_client_instance
            
            mock_model = Mock()
            mock_load_model.return_value = mock_model
            
            result = temp_registry.get_latest_model("test_component")
            
            assert result is not None
            assert "model" in result
            assert "metadata" in result
            assert "version" in result
            assert result["version"] == "2"
            assert result["metadata"]["component"] == "test_component"


class TestModelListing:
    """Test model listing functionality"""
    
    def test_list_models_empty(self, temp_registry):
        """Test listing models when no models are registered"""
        models = temp_registry.list_models()
        assert isinstance(models, list)
        assert len(models) == 0
    
    def test_list_models_with_data(self, temp_registry):
        """Test listing models with registered models"""
        # Create multiple metadata files
        components = ["engine", "transmission", "brakes"]
        
        for component in components:
            metadata_path = temp_registry.registry_path / f"{component}_metadata.json"
            metadata = {
                "component": component,
                "model_type": "RandomForestClassifier",
                "auc_score": 0.9 + np.random.rand() * 0.1,
                "training_date": datetime.utcnow().isoformat(),
                "features": [f"feature_{i}" for i in range(5)]
            }
            
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f)
        
        models = temp_registry.list_models()
        assert len(models) == 3
        
        # Check structure of returned data
        for model in models:
            assert "component" in model
            assert "model_type" in model
            assert "auc_score" in model
            assert "training_date" in model
            assert "features_count" in model
    
    def test_list_models_partial_data(self, temp_registry):
        """Test listing models with incomplete metadata"""
        metadata_path = temp_registry.registry_path / "test_component_metadata.json"
        metadata = {
            "component": "test_component"
            # Missing optional fields
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        models = temp_registry.list_models()
        assert len(models) == 1
        assert models[0]["component"] == "test_component"
        assert models[0].get("auc_score") is None


class TestModelPromotion:
    """Test model promotion functionality"""
    
    def test_promote_model_success(self, temp_registry):
        """Test successful model promotion"""
        with patch('backend.ml.model_registry.mlflow.tracking.MlflowClient') as mock_client:
            mock_client_instance = Mock()
            mock_client_instance.transition_model_version_stage.return_value = None
            mock_client.return_value = mock_client_instance
            
            result = temp_registry.promote_model("test_component", "1", "Production")
            assert result is True
            
            mock_client_instance.transition_model_version_stage.assert_called_with(
                name="test_component_failure_predictor",
                version="1",
                stage="Production"
            )
    
    def test_promote_model_failure(self, temp_registry):
        """Test model promotion failure handling"""
        with patch('backend.ml.model_registry.mlflow.tracking.MlflowClient') as mock_client:
            mock_client_instance = Mock()
            mock_client_instance.transition_model_version_stage.side_effect = Exception("Promotion failed")
            mock_client.return_value = mock_client_instance
            
            result = temp_registry.promote_model("test_component", "1", "Production")
            assert result is False
    
    def test_promote_model_different_stages(self, temp_registry):
        """Test promoting to different stages"""
        stages = ["Production", "Staging", "Archived"]
        
        with patch('backend.ml.model_registry.mlflow.tracking.MlflowClient') as mock_client:
            mock_client_instance = Mock()
            mock_client_instance.transition_model_version_stage.return_value = None
            mock_client.return_value = mock_client_instance
            
            for stage in stages:
                result = temp_registry.promote_model("test_component", "1", stage)
                assert result is True


class TestModelPerformance:
    """Test model performance retrieval"""
    
    def test_get_model_performance_not_found(self, temp_registry):
        """Test getting performance for non-existent model"""
        performance = temp_registry.get_model_performance("nonexistent")
        assert performance == {}
    
    def test_get_model_performance_success(self, temp_registry, sample_model_info):
        """Test getting model performance metrics"""
        # Create metadata file
        metadata_path = temp_registry.registry_path / "test_component_metadata.json"
        metadata = {
            "component": "test_component",
            "model_type": sample_model_info["model_type"],
            "auc_score": sample_model_info["auc_score"],
            "features": sample_model_info["features"],
            "training_date": sample_model_info["training_date"].isoformat()
        }
        
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f)
        
        performance = temp_registry.get_model_performance("test_component")
        
        assert performance["component"] == "test_component"
        assert performance["auc_score"] == sample_model_info["auc_score"]
        assert "features" in performance
        assert "training_date" in performance


class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def test_corrupted_metadata_file(self, temp_registry):
        """Test handling of corrupted metadata files"""
        metadata_path = temp_registry.registry_path / "corrupted_metadata.json"
        with open(metadata_path, 'w') as f:
            f.write("invalid json content")
        
        models = temp_registry.list_models()
        # Should handle gracefully and not crash
        assert isinstance(models, list)
    
    def test_empty_metadata_file(self, temp_registry):
        """Test handling of empty metadata files"""
        metadata_path = temp_registry.registry_path / "empty_metadata.json"
        with open(metadata_path, 'w') as f:
            f.write("")
        
        models = temp_registry.list_models()
        assert isinstance(models, list)
    
    def test_permission_error_handling(self, temp_registry):
        """Test handling of file permission errors"""
        # This test might need to be skipped on some systems
        try:
            # Try to create a file in a non-writable location
            with patch('pathlib.Path.mkdir') as mock_mkdir:
                mock_mkdir.side_effect = PermissionError("Permission denied")
                
                with tempfile.TemporaryDirectory() as temp_dir:
                    with pytest.raises(PermissionError):
                        ModelRegistry(registry_path=temp_dir + "/nonexistent")
        except (PermissionError, OSError):
            pytest.skip("Permission test not applicable on this system")


class TestIntegration:
    """Integration tests for model registry"""
    
    def test_full_model_lifecycle(self, temp_registry, sample_model_info, trained_model):
        """Test complete model lifecycle: register -> list -> get performance"""
        # Register model
        model_path = temp_registry.registry_path / "integration_model.pkl"
        joblib.dump(trained_model, model_path)
        sample_model_info["model_path"] = str(model_path)
        
        with patch('mlflow.start_run') as mock_start_run, \
             patch('mlflow.log_params') as mock_log_params, \
             patch('mlflow.log_metrics') as mock_log_metrics, \
             patch('mlflow.sklearn.log_model') as mock_log_model, \
             patch('mlflow.active_run') as mock_active_run:
            
            mock_run = Mock()
            mock_run.info.run_id = "integration-test-run"
            mock_active_run.return_value = mock_run
            mock_start_run.return_value.__enter__ = Mock(return_value=mock_run)
            mock_start_run.return_value.__exit__ = Mock(return_value=None)
            
            run_id = temp_registry.register_model("integration_component", sample_model_info)
            assert run_id is not None
        
        # List models
        models = temp_registry.list_models()
        assert len(models) == 1
        assert models[0]["component"] == "integration_component"
        
        # Get performance
        performance = temp_registry.get_model_performance("integration_component")
        assert performance["component"] == "integration_component"
        assert performance["auc_score"] == sample_model_info["auc_score"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
