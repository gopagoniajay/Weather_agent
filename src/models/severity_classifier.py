import pandas as pd
import numpy as np
import xgboost as xgb
import joblib
import os
from sklearn.model_selection import train_test_split
from typing import Tuple, List

class SeverityClassifier:
    """
    Classifies disaster severity using XGBoost.
    """
    
    def __init__(self, objective: str = "multi:softmax", num_class: int = 4):
        self.objective = objective
        self.num_class = num_class
        self.model = xgb.XGBClassifier(objective=objective, num_class=num_class, use_label_encoder=False, eval_metric='mlogloss')
        self.is_fitted = False
        self.feature_columns = []

    def fit(self, X: pd.DataFrame, y: pd.Series, feature_columns: List[str]):
        """
        Trains the classifier.
        """
        self.feature_columns = feature_columns
        
        # Ensure y is encoded (0 to num_class-1)
        # Assuming y is already preprocessed to integers
        
        self.model.fit(X[feature_columns], y)
        self.is_fitted = True
        print("Severity Classifier fitted.")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predicts severity class.
        """
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")
        
        missing_cols = set(self.feature_columns) - set(X.columns)
        if missing_cols:
            raise ValueError(f"Missing columns for prediction: {missing_cols}")
            
        return self.model.predict(X[self.feature_columns])
        
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predicts probability of each class.
        """
        if not self.is_fitted:
             raise ValueError("Model is not fitted. Call fit() first.")
        return self.model.predict_proba(X[self.feature_columns])

    def save(self, filepath: str = "src/models/severity_classifier.pkl"):
        """
        Saves the trained model to disk.
        """
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Cannot save.")
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")

    def load(self, filepath: str = "src/models/severity_classifier.pkl"):
        """
        Loads a trained model.
        """
        if os.path.exists(filepath):
            self.model = joblib.load(filepath)
            self.is_fitted = True
            print(f"Model loaded from {filepath}")
        else:
            print(f"Model file not found: {filepath}")
