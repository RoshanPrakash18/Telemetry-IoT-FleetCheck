"""Advanced ensemble methods for improved model performance"""

import numpy as np
from sklearn.ensemble import (
    StackingClassifier, 
    VotingClassifier,
    RandomForestClassifier,
    GradientBoostingClassifier,
    ExtraTreesClassifier
)
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
from catboost import CatBoostClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import roc_auc_score
import logging
from typing import Dict, List, Any, Tuple

class EnsembleBuilder:
    """Build and optimize ensemble models"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        
    def create_stacking_ensemble(self, base_models: List[Tuple[str, Any]], meta_model=None) -> StackingClassifier:
        """Create stacking ensemble with specified base models"""
        
        if meta_model is None:
            meta_model = LogisticRegression(random_state=42)
        
        stacking_model = StackingClassifier(
            estimators=base_models,
            final_estimator=meta_model,
            cv=5,
            stack_method='auto',
            n_jobs=-1,
            passthrough=False
        )
        
        return stacking_model
    
    def create_voting_ensemble(self, models: List[Tuple[str, Any]], voting: str = 'soft') -> VotingClassifier:
        """Create voting ensemble with specified models"""
        
        voting_model = VotingClassifier(
            estimators=models,
            voting=voting,
            n_jobs=-1
        )
        
        return voting_model
    
    def get_default_ensemble_models(self) -> Dict[str, Any]:
        """Get default ensemble model configurations"""
        
        base_models = [
            ('rf', RandomForestClassifier(
                n_estimators=200,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )),
            ('gb', GradientBoostingClassifier(
                n_estimators=200,
                max_depth=5,
                learning_rate=0.1,
                random_state=42
            )),
            ('xgb', XGBClassifier(
                n_estimators=200,
                max_depth=5,
                learning_rate=0.1,
                random_state=42,
                n_jobs=-1
            )),
            ('lgb', LGBMClassifier(
                n_estimators=200,
                max_depth=5,
                learning_rate=0.1,
                random_state=42,
                n_jobs=-1
            )),
            ('cat', CatBoostClassifier(
                iterations=200,
                depth=6,
                learning_rate=0.1,
                random_state=42,
                verbose=False
            ))
        ]
        
        return {
            'stacking': self.create_stacking_ensemble(base_models),
            'voting_soft': self.create_voting_ensemble(base_models, voting='soft'),
            'voting_hard': self.create_voting_ensemble(base_models, voting='hard')
        }
    
    def optimize_ensemble_weights(self, X, y, models: List[Tuple[str, Any]], cv_folds: int = 5) -> Dict[str, float]:
        """Optimize ensemble weights using cross-validation"""
        
        from sklearn.model_selection import KFold
        
        kf = KFold(n_splits=cv_folds, shuffle=True, random_state=42)
        weights = np.ones(len(models)) / len(models)
        
        best_weights = weights
        best_score = 0
        
        # Simple grid search for weights
        weight_grids = np.linspace(0, 1, 11)
        
        for w1 in weight_grids:
            for w2 in weight_grids:
                for w3 in weight_grids:
                    for w4 in weight_grids:
                        w5 = 1 - (w1 + w2 + w3 + w4)
                        if w5 >= 0:
                            current_weights = [w1, w2, w3, w4, w5]
                            
                            scores = []
                            for train_idx, val_idx in kf.split(X):
                                X_train, X_val = X[train_idx], X[val_idx]
                                y_train, y_val = y[train_idx], y[val_idx]
                                
                                # Train individual models
                                predictions = []
                                for i, (name, model) in enumerate(models):
                                    model_clone = model.__class__(**model.get_params())
                                    model_clone.fit(X_train, y_train)
                                    pred = model_clone.predict_proba(X_val)[:, 1]
                                    predictions.append(pred * current_weights[i])
                                
                                # Weighted average
                                ensemble_pred = np.sum(predictions, axis=0)
                                score = roc_auc_score(y_val, ensemble_pred)
                                scores.append(score)
                            
                            avg_score = np.mean(scores)
                            if avg_score > best_score:
                                best_score = avg_score
                                best_weights = current_weights
        
        return dict(zip([name for name, _ in models], best_weights))

class AdvancedEnsemble:
    """Advanced ensemble with custom blending and stacking"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.models = []
        self.weights = []
        
    def add_model(self, model, weight: float = 1.0):
        """Add a model to the ensemble"""
        self.models.append(model)
        self.weights.append(weight)
        
    def fit(self, X, y):
        """Fit all models in the ensemble"""
        for model in self.models:
            model.fit(X, y)
            
    def predict_proba(self, X):
        """Predict probabilities using weighted average"""
        predictions = []
        for model, weight in zip(self.models, self.weights):
            pred = model.predict_proba(X)[:, 1]
            predictions.append(pred * weight)
        
        return np.sum(predictions, axis=0) / np.sum(self.weights)
    
    def predict(self, X):
        """Predict classes"""
        proba = self.predict_proba(X)
        return (proba > 0.5).astype(int)
