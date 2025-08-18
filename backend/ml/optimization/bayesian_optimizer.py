"""Bayesian optimization for hyperparameter tuning using Optuna"""

import optuna
from optuna.samplers import TPESampler
from optuna.pruners import MedianPruner
import numpy as np
from sklearn.model_selection import cross_val_score
from sklearn.metrics import roc_auc_score
import logging
from typing import Dict, Any, Tuple
import joblib

class BayesianOptimizer:
    """Advanced hyperparameter optimization using Optuna"""
    
    def __init__(self, model_class, param_space: Dict[str, Any], cv_folds: int = 5):
        self.model_class = model_class
        self.param_space = param_space
        self.cv_folds = cv_folds
        self.logger = logging.getLogger(__name__)
        
    def optimize(self, X, y, n_trials: int = 100, timeout: int = 3600) -> Dict[str, Any]:
        """Run Bayesian optimization"""
        
        def objective(trial):
            # Sample hyperparameters
            params = {}
            for param_name, param_config in self.param_space.items():
                if param_config['type'] == 'int':
                    params[param_name] = trial.suggest_int(
                        param_name, 
                        param_config['min'], 
                        param_config['max']
                    )
                elif param_config['type'] == 'float':
                    params[param_name] = trial.suggest_float(
                        param_name,
                        param_config['min'],
                        param_config['max'],
                        log=param_config.get('log', False)
                    )
                elif param_config['type'] == 'categorical':
                    params[param_name] = trial.suggest_categorical(
                        param_name,
                        param_config['choices']
                    )
            
            # Create model with sampled parameters
            model = self.model_class(**params, random_state=42)
            
            # Cross-validation score
            scores = cross_val_score(
                model, X, y, 
                cv=self.cv_folds, 
                scoring='roc_auc',
                n_jobs=-1
            )
            
            return np.mean(scores)
        
        # Create study
        study = optuna.create_study(
            direction='maximize',
            sampler=TPESampler(seed=42),
            pruner=MedianPruner()
        )
        
        # Run optimization
        study.optimize(objective, n_trials=n_trials, timeout=timeout)
        
        return {
            'best_params': study.best_params,
            'best_score': study.best_value,
            'study': study
        }

class OptunaConfig:
    """Configuration for Optuna optimization"""
    
    @staticmethod
    def get_xgboost_space():
        return {
            'n_estimators': {'type': 'int', 'min': 100, 'max': 1000},
            'max_depth': {'type': 'int', 'min': 3, 'max': 10},
            'learning_rate': {'type': 'float', 'min': 0.01, 'max': 0.3, 'log': True},
            'subsample': {'type': 'float', 'min': 0.6, 'max': 1.0},
            'colsample_bytree': {'type': 'float', 'min': 0.6, 'max': 1.0},
            'min_child_weight': {'type': 'int', 'min': 1, 'max': 10}
        }
    
    @staticmethod
    def get_lightgbm_space():
        return {
            'n_estimators': {'type': 'int', 'min': 100, 'max': 1000},
            'max_depth': {'type': 'int', 'min': 3, 'max': 10},
            'learning_rate': {'type': 'float', 'min': 0.01, 'max': 0.3, 'log': True},
            'num_leaves': {'type': 'int', 'min': 20, 'max': 300},
            'feature_fraction': {'type': 'float', 'min': 0.5, 'max': 1.0},
            'bagging_fraction': {'type': 'float', 'min': 0.5, 'max': 1.0},
            'bagging_freq': {'type': 'int', 'min': 1, 'max': 10}
        }
    
    @staticmethod
    def get_catboost_space():
        return {
            'iterations': {'type': 'int', 'min': 100, 'max': 1000},
            'depth': {'type': 'int', 'min': 4, 'max': 10},
            'learning_rate': {'type': 'float', 'min': 0.01, 'max': 0.3, 'log': True},
            'l2_leaf_reg': {'type': 'float', 'min': 1e-8, 'max': 10.0, 'log': True},
            'border_count': {'type': 'int', 'min': 32, 'max': 255}
        }
