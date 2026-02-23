from typing import Dict, Any, List
import pandas as pd
import numpy as np
from src.models.anomaly_detector import AnomalyDetector
from src.models.severity_classifier import SeverityClassifier
from src.engine.notification_service import NotificationService

class RuleEngine:
    """
    Evaluates incoming data against rules and models to trigger alerts.
    """
    
    def __init__(self, 
                 anomaly_detector: AnomalyDetector, 
                 severity_classifier: SeverityClassifier,
                 notification_service: NotificationService):
        self.anomaly_detector = anomaly_detector
        self.severity_classifier = severity_classifier
        self.notification_service = notification_service
        self.anomaly_threshold = -0.5 # Example threshold

    def evaluate(self, data: pd.DataFrame, context: str = "weather"):
        """
        Evaluates a batch of data for potential alerts.
        """
        # 1. Anomaly Detection
        try:
            anomaly_scores = self.anomaly_detector.score(data)
            anomalies = data[anomaly_scores < self.anomaly_threshold]
        except Exception as e:
            print(f"Error in anomaly detection: {e}")
            return

        if anomalies.empty:
            return

        # 2. Severity Classification for Anomalies
        try:
            severity_preds = self.severity_classifier.predict(anomalies)
        except Exception as e:
            print(f"Error in severity classification: {e}")
            return
            
        # 3. Alert Generation
        for idx, (index, row) in enumerate(anomalies.iterrows()):
            severity_level = severity_preds[idx]
            
            # Additional Rules
            confidence = 1.0 # Placeholder for confidence fusion logic
            
            if context == "seismic" and row.get('magnitude', 0) > 5.0:
                 severity_level = max(severity_level, 3) # Force high severity
            
            alert_data = {
                'timestamp': row.get('time', pd.Timestamp.now()),
                'location': f"{row.get('latitude')}, {row.get('longitude')}",
                'severity': severity_level,
                'confidence': confidence,
                'type': context,
                'action': self._get_action(severity_level)
            }
            
            self.notification_service.broadcast_alert(alert_data)

    def _get_action(self, severity: int) -> str:
        if severity >= 3:
            return "EVACUATE IMMEDIATELY"
        elif severity == 2:
            return "PREPARE FOR EVACUATION"
        elif severity == 1:
            return "MONITOR SITUATION"
        else:
            return "NO ACTION REQUIRED"
