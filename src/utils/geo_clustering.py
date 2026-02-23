import numpy as np
import pandas as pd
from sklearn.cluster import DBSCAN
from geopy.distance import great_circle
from typing import List, Dict, Any

class GeoClusterer:
    """
    Clusters geospatial points to identify impact zones.
    """
    
    def __init__(self, eps_km: float = 10.0, min_samples: int = 3):
        """
        Args:
            eps_km (float): The maximum distance between two samples for one to be considered as in the neighborhood of the other.
            min_samples (int): The number of samples (or total weight) in a neighborhood for a point to be considered as a core point.
        """
        self.eps_km = eps_km
        self.min_samples = min_samples
        # Earth radius in km approx 6371
        self.kms_per_radian = 6371.0088

    def cluster_alerts(self, alerts: pd.DataFrame, lat_col: str = 'latitude', lon_col: str = 'longitude') -> pd.DataFrame:
        """
        Clusters alerts based on lat/lon.
        
        Args:
            alerts (pd.DataFrame): DataFrame containing alert data.
            lat_col (str): Column name for latitude.
            lon_col (str): Column name for longitude.
            
        Returns:
            pd.DataFrame: Original DataFrame with a 'cluster_id' column.
        """
        if alerts.empty:
            return alerts

        coords = alerts[[lat_col, lon_col]].values
        
        # DBSCAN requires radians for haversine metric
        coords_rad = np.radians(coords)
        
        epsilon = self.eps_km / self.kms_per_radian
        
        db = DBSCAN(eps=epsilon, min_samples=self.min_samples, algorithm='ball_tree', metric='haversine')
        cluster_labels = db.fit_predict(coords_rad)
        
        alerts_clustered = alerts.copy()
        alerts_clustered['cluster_id'] = cluster_labels
        
        return alerts_clustered

    def get_cluster_centroids(self, clustered_alerts: pd.DataFrame) -> pd.DataFrame:
        """
        Calculates centroids for each cluster.
        """
        if 'cluster_id' not in clustered_alerts.columns:
             raise ValueError("Dataframe must have 'cluster_id' column.")
             
        # Filter out noise (-1)
        valid_clusters = clustered_alerts[clustered_alerts['cluster_id'] != -1]
        
        if valid_clusters.empty:
            return pd.DataFrame()
            
        centroids = valid_clusters.groupby('cluster_id')[['latitude', 'longitude']].mean().reset_index()
        return centroids
