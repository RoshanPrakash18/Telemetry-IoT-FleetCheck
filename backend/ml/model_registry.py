"""Model registry for managing ML models in production"""

import os
import json
import joblib
import mlflow
import mlflow.sklearn
from datetime import datetime
from typing import Dict, Any, Optional, List
import logging
from pathlib import Path
import pandas as pd
from fastapi import HTTPException

logger = logging.getLogger(__name__)


class ModelRegistry:
    """Registry for managing ML models with versioning and metadata"""
    
    def __init__(self, mlflow_uri: str = "http://localhost:5000", 
                 registry_path: str = "models"):
        """Initialize model registry"""
        
        self.mlflow_uri = mlflow_uri
        self.registry_path = Path(registry_path)
        self.registry_path.mkdir(exist_ok=True)
        
        # Initialize MLflow
        mlflow.set_tracking_uri(mlflow_uri)
        self.client = mlflow.tracking.MlflowClient()
        
        # Ensure experiments exist
        self._setup_experiments()
        
    def _setup_experiments(self):
        """Setup MLflow experiments"""
        
        experiments = [
            "predictive_maintenance",
            "failure_prediction",
            "model_validation"
        ]
        
        for exp_name in experiments:
            try:
                mlflow.create_experiment(exp_name)
            except mlflow.exceptions.MlflowException:
                # Experiment already exists
                pass
    
    def register_model(self, component: str, model_info: Dict[str, Any]) -> str:
        """Register a new model version"""
        
        logger.info(f"Registering model for {component}")
        
        # Start MLflow run
        experiment_name = f"predictive_maintenance"
        mlflow.set_experiment(experiment_name)
        
        with mlflow.start_run(run_name=f"{component}_model"):
            # Log parameters
            mlflow.log_params({
                "component": component,
                "model_type": model_info.get("model_type", "unknown"),
                "features": len(model_info.get("features", []))
            })
            
            # Log metrics
            mlflow.log_metrics({
                "auc_score": model_info.get("auc_score", 0),
                "feature_count": len(model_info.get("features", []))
            })
            
            # Log model
            model_path = model_info.get("model_path")
            if model_path and os.path.exists(model_path):
                model = joblib.load(model_path)
                mlflow.sklearn.log_model(
                    model, 
                    f"{component}_model",
                    registered_model_name=f"{component}_failure_predictor"
                )
                
                # Log feature importance
                if "feature_importance" in model_info:
                    importance_df = pd.DataFrame(
                        list(model_info["feature_importance"].items()),
                        columns=["feature", "importance"]
                    ).sort_values("importance", ascending=False)
                    
                    importance_path = f"feature_importance_{component}.csv"
                    importance_df.to_csv(importance_path, index=False)
                    mlflow.log_artifact(importance_path)
                    os.remove(importance_path)
            
            # Create model metadata
            metadata = {
                "component": component,
                "model_type": model_info.get("model_type"),
                "auc_score": model_info.get("auc_score"),
                "training_date": model_info.get("training_date", datetime.utcnow()).isoformat(),
                "features": model_info.get("features", []),
                "feature_importance": model_info.get("feature_importance", {}),
                "mlflow_run_id": mlflow.active_run().info.run_id
            }
            
            # Save metadata locally
            metadata_path = self.registry_path / f"{component}_metadata.json"
            with open(metadata_path, "w") as f:
                json.dump(metadata, f, indent=2)
        
        logger.info(f"Successfully registered model for {component}")
        
        return mlflow.active_run().info.run_id
    
    def get_latest_model(self, component: str) -> Optional[Dict[str, Any]]:
        """Get the latest model for a component"""
        
        try:
            # Get latest version from MLflow
            latest_versions = self.client.get_latest_versions(
                name=f"{component}_failure_predictor",
                stages=["Production", "Staging"]
            )
            
            if latest_versions:
                version = latest_versions[0]
                
                # Load metadata
                metadata_path = self.registry_path / f"{component}_metadata.json"
                if metadata_path.exists():
                    with open(metadata_path, "r") as f:
                        metadata = json.load(f)
                    
                    # Load model
                    model = mlflow.sklearn.load_model(
                        f"models:/{component}_failure_predictor/{version.version}"
                    )
                    
                    return {
                        "model": model,
                        "metadata": metadata,
                        "version": version.version
                    }
        
        except Exception as e:
            logger.error(f"Error getting latest model for {component}: {str(e)}")
        
        return None
    
    def list_models(self) -> List[Dict[str, Any]]:
        """List all registered models"""
        
        models = []
        
        # Get all model files
        for metadata_file in self.registry_path.glob("*_metadata.json"):
            component = metadata_file.stem.replace("_metadata", "")
            
            with open(metadata_file, "r") as f:
                metadata = json.load(f)
            
            models.append({
                "component": component,
                "model_type": metadata.get("model_type"),
                "auc_score": metadata.get("auc_score"),
                "training_date": metadata.get("training_date"),
                "features_count": len(metadata.get("features", []))
            })
        
        return models
    
    def promote_model(self, component: str, version: str, stage: str = "Production"):
        """Promote a model to a specific stage"""
        
        try:
            self.client.transition_model_version_stage(
                name=f"{component}_failure_predictor",
                version=version,
                stage=stage
            )
            logger.info(f"Promoted {component} model version {version} to {stage}")
            return True
        except Exception as e:
            logger.error(f"Error promoting model: {str(e)}")
            return False
    
    def get_model_performance(self, component: str) -> Dict[str, Any]:
        """Get model performance metrics"""
        
        model_info = self.get_latest_model(component)
        if model_info:
            return {
                "component": component,
                "auc_score": model_info["metadata"].get("auc_score", 0),
                "features": model_info["metadata"].get("features", []),
                "training_date": model_info["metadata"].get("training_date"),
                "version": model_info.get("version")
            }
        
        return {}
