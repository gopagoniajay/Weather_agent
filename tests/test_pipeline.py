import unittest
import pandas as pd
import numpy as np
import os
import shutil
import sys

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.data.preprocessor import Preprocessor
from src.models.anomaly_detector import AnomalyDetector
from src.models.severity_classifier import SeverityClassifier

class TestPipeline(unittest.TestCase):

    def setUp(self):
        # Create dummy data
        self.df = pd.DataFrame({
            'temp': np.random.normal(20, 5, 100),
            'wind': np.random.normal(10, 2, 100),
            'humidity': np.random.normal(50, 10, 100)
        })
        self.anomaly_detector = AnomalyDetector(contamination=0.1)
        self.severity_classifier = SeverityClassifier(num_class=3)
        self.preprocessor = Preprocessor()
        
        # Create temp dir for models
        if not os.path.exists("tests/models"):
            os.makedirs("tests/models")

    def tearDown(self):
        if os.path.exists("tests/models"):
            shutil.rmtree("tests/models")

    def test_end_to_end_flow(self):
        # 1. Preprocessing
        print("Testing Preprocessing...")
        cleaned_df = self.preprocessor.clean_data(self.df)
        scaled_df = self.preprocessor.fit_transform(cleaned_df, ['temp', 'wind'])
        self.assertTrue(self.preprocessor.is_fitted)
        
        # 2. Anomaly Detection
        print("Testing Anomaly Detection...")
        self.anomaly_detector.fit(scaled_df, ['temp', 'wind'])
        preds = self.anomaly_detector.predict(scaled_df)
        self.assertEqual(len(preds), 100)
        
        # Save/Load
        model_path = "tests/models/anomaly_detector.pkl"
        self.anomaly_detector.save(model_path)
        self.assertTrue(os.path.exists(model_path))
        
        # 3. Severity Classification
        print("Testing Severity Classification...")
        # Create dummy targets (0, 1, 2)
        y = np.random.randint(0, 3, 100)
        self.severity_classifier.fit(scaled_df, y, ['temp', 'wind'])
        severity_preds = self.severity_classifier.predict(scaled_df)
        self.assertEqual(len(severity_preds), 100)

if __name__ == '__main__':
    unittest.main()
