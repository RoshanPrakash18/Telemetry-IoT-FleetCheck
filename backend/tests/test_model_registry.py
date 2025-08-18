"""Tests for the model registry functionality"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime
import tempfile
import os
from pathlib import Path
import json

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
        "features": ["feature1", "feature2", "feature3"],
        "training_date": datetime.utcnow(),
        "feature_importance": {
            "feature1": 0.5,
            "feature2": 0.3,
            "feature3": 0.2
        },
        "hyperparameters": {
            "n_estimators": 100,
            "max_depth": 10
        }
    }


class TestModelRegistry:
    """Test cases for ModelRegistry"""
    
    def test_initialization(self, temp_registry):
        """Test registry initialization"""
        # The URI should be a file:// URI since we're using local file-based tracking
        assert temp_registry.mlflow_uri.startswith("file://")
        assert temp_registry.registry_path.exists()
    
    def test_register_model(self, temp_registry, sample_model_info):
        """Test model registration"""
        # Create a simple model file
        from sklearn.ensemble import RandomForestClassifier
        model = RandomForestClassifier(n_estimators=10)
        model.fit(np.random.rand(100, 3), np.random.randint(0, 2, 100))
        
        model_path = temp_registry.registry_path / "test_model.pkl"
        import joblib
        joblib.dump(model, model_path)
        
        sample_model_info["model_path"] = str(model_path)
        
        # Register model
        run_id = temp_registry.register_model("test_component", sample_model_info)
        assert run_id is not None
    
    def test_get_latest_model(self, temp_registry, sample_model_info):
        """Test getting latest model"""
        # This test would require actual MLflow setup
        # For now, test the error handling
        result = temp_registry.get_latest_model("nonexistent")
        assert result is None
    
    def test_list_models(self, temp_registry):
        """Test listing models"""
        models = temp_registry.list_models()
        assert isinstance(models, list)
    
    def test_validate_model(self, temp_registry):
        """Test model validation"""
        # Create test data
        test_data = pd.DataFrame({
            'feature1': np.random.rand(50),
            'feature2': np.random.rand(50),
            'feature3': np.random.rand(50),
            'target': np.random.randint(0, 2, 50)
        })
        
        # Test validation without model
        with pytest.raises(ValueError):
            temp_registry.validate_model("nonexistent", test_data, "target")
    
    def test_model_drift_detection(self, temp_registry):
        """Test model drift detection"""
        # Create test data
        recent_data = pd.DataFrame({
            'feature1': np.random.normal(0, 1, 100),
            'feature2': np.random.normal(0, 1, 100),
            'feature3': np.random.normal(0, 1, 100)
        })
        
        reference_data = pd.DataFrame({
            'feature1': np.random.normal(0, 1, 100),
            'feature2': np.random.normal(0, 1, 100),
            'feature3': np.random.normal(0, 1, 100)
        })
        
        # Test drift detection
        result = temp_registry.get_model_drift("test", recent_data, reference_data)
        assert isinstance(result, dict)
        assert "drift_detected" in result


if __name__ == "__main__":
    pytest.main([__file__])
