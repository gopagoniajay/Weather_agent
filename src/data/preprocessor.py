import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from typing import Tuple, Optional

class Preprocessor:
    """
    Handles data cleaning and feature scaling.
    """
    
    def __init__(self):
        self.scaler = StandardScaler()
        self.is_fitted = False

    def clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Basic cleaning: drop duplicates, handle missing values.
        """
        df = df.drop_duplicates()
        df = df.fillna(method='ffill').fillna(method='bfill') # Simple imputation
        return df

    def extract_time_features(self, df: pd.DataFrame, time_col: str) -> pd.DataFrame:
        """
        Extracts month, day, hour from timestamp.
        """
        if time_col not in df.columns:
            return df
            
        df[time_col] = pd.to_datetime(df[time_col])
        df['month'] = df[time_col].dt.month
        df['day'] = df[time_col].dt.day
        df['hour'] = df[time_col].dt.hour
        return df

    def fit_transform(self, X: pd.DataFrame, numeric_cols: list) -> pd.DataFrame:
        """
        Fits scaler on data and transforms it.
        """
        if not numeric_cols:
            return X
            
        X_copy = X.copy()
        X_copy[numeric_cols] = self.scaler.fit_transform(X_copy[numeric_cols])
        self.is_fitted = True
        return X_copy

    def transform(self, X: pd.DataFrame, numeric_cols: list) -> pd.DataFrame:
        """
        Transforms data using fitted scaler.
        """
        if not self.is_fitted:
            raise ValueError("Scaler is not fitted. Call fit_transform first.")
            
        if not numeric_cols:
            return X
            
        X_copy = X.copy()
        X_copy[numeric_cols] = self.scaler.transform(X_copy[numeric_cols])
        return X_copy
