import pandas as pd
import os
from typing import Optional

class DataLoader:
    """
    Handles loading of historical datasets for training and validation.
    """
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir

    def load_noaa_data(self, filename: str = "ghcn_daily.csv") -> Optional[pd.DataFrame]:
        """
        Loads NOAA Global Historical Climatology Network data.
        Expected columns: DATE, ELEMENT, VALUE, STATION, etc.
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            return None
            
        try:
            df = pd.read_csv(filepath, parse_dates=['DATE'])
            print(f"Loaded NOAA data: {df.shape}")
            return df
        except Exception as e:
            print(f"Error loading NOAA data: {e}")
            return None

    def load_crisisbench_data(self, filename: str = "crisisbench.csv") -> Optional[pd.DataFrame]:
        """
        Loads CrisisBench dataset for event ground truth.
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            return None
            
        try:
            df = pd.read_csv(filepath)
            print(f"Loaded CrisisBench data: {df.shape}")
            return df
        except Exception as e:
            print(f"Error loading CrisisBench data: {e}")
            return None

    def load_earthquake_data(self, filename: str = "usgs_earthquakes.csv") -> Optional[pd.DataFrame]:
        """
        Loads historical USGS earthquake data.
        """
        filepath = os.path.join(self.data_dir, filename)
        if not os.path.exists(filepath):
            print(f"File not found: {filepath}")
            return None

        try:
            df = pd.read_csv(filepath, parse_dates=['time'])
            print(f"Loaded Earthquake data: {df.shape}")
            return df
        except Exception as e:
            print(f"Error loading Earthquake data: {e}")
            return None
