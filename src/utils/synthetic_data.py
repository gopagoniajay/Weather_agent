import pandas as pd
import numpy as np
from datetime import datetime, timedelta

def generate_weather_history(days: int = 365, start_date: datetime = None) -> pd.DataFrame:
    """
    Generates synthetic weather data for a given number of days.
    """
    if start_date is None:
        start_date = datetime.now() - timedelta(days=days)
        
    dates = [start_date + timedelta(days=i) for i in range(days)]
    
    # Generate synthetic temperature (sinusoidal + noise)
    temps = [15 + 10 * np.sin(2 * np.pi * i / 365) + np.random.normal(0, 2) for i in range(days)]
    
    # Generate synthetic wind speed (gamma distribution)
    winds = np.random.gamma(shape=2, scale=2, size=days)
    
    df = pd.DataFrame({
        'DATE': dates,
        'temp': temps,
        'wind': winds
    })
    
    return df

def generate_seismic_history(events: int = 100) -> pd.DataFrame:
    """
    Generates synthetic seismic data.
    """
    # Random magnitudes (mostly small, few large)
    magnitudes = np.random.exponential(scale=1.5, size=events) + 2.0
    magnitudes = np.clip(magnitudes, 2.0, 9.0)
    
    # Random depths
    depths = np.random.uniform(5, 700, size=events)
    
    # Random timestamps
    end_time = datetime.now()
    start_time = end_time - timedelta(days=365)
    timestamps = [start_time + timedelta(seconds=np.random.randint(0, 365*24*3600)) for _ in range(events)]
    
    df = pd.DataFrame({
        'time': timestamps,
        'magnitude': magnitudes,
        'depth': depths,
        'latitude': np.random.uniform(-90, 90, size=events),
        'longitude': np.random.uniform(-180, 180, size=events)
    })
    
    return df.sort_values('time')
