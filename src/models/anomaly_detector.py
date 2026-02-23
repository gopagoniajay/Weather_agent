import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
import joblib
import os
from typing import Optional

class AnomalyDetector:
    """
    Detects anomalies in time-series data using Isolation Forest.
    """
    
    def __init__(self, contamination: float = 0.01, random_state: int = 42):
        self.model = IsolationForest(contamination=contamination, random_state=random_state)
        self.is_fitted = False
        self.feature_columns = []

    def fit(self, X: pd.DataFrame, feature_columns: list):
        """
        Trains the anomaly detection model.
        """
        self.feature_columns = feature_columns
        self.model.fit(X[feature_columns])
        self.is_fitted = True
        print("Anomaly Detector fitted.")

    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Predicts if a sample is an anomaly (-1) or normal (1).
        
        Returns:
            np.ndarray: -1 for anomaly, 1 for normal.
        """
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")
        
        # Ensure input has the same columns
        missing_cols = set(self.feature_columns) - set(X.columns)
        if missing_cols:
            raise ValueError(f"Missing columns for prediction: {missing_cols}")
            
        return self.model.predict(X[self.feature_columns])

    def score(self, X: pd.DataFrame) -> np.ndarray:
        """
        Returns the anomaly score. Lower is more anomalous.
        """
        if not self.is_fitted:
            raise ValueError("Model is not fitted. Call fit() first.")
        return self.model.decision_function(X[self.feature_columns])

    def save(self, filepath: str = "src/models/anomaly_detector.pkl"):
        """
        Saves the trained model.
        """
        if not self.is_fitted:
             raise ValueError("Model is not fitted. Cannot save.")
        joblib.dump(self.model, filepath)
        print(f"Model saved to {filepath}")

    def load(self, filepath: str = "src/models/anomaly_detector.pkl"):
        """
        Loads a trained model.
        """
        if os.path.exists(filepath):
            self.model = joblib.load(filepath)
            self.is_fitted = True
            print(f"Model loaded from {filepath}")
        else:
            print(f"Model file not found: {filepath}")
