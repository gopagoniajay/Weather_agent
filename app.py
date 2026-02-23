import os
import json
import time
import pandas as pd
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

from src.data.weather_client import WeatherClient
from src.data.seismic_client import SeismicClient
from src.models.anomaly_detector import AnomalyDetector
from src.models.severity_classifier import SeverityClassifier
from src.engine.notification_service import NotificationService
from src.engine.rule_engine import RuleEngine

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Initialize Components
weather_client = WeatherClient()
seismic_client = SeismicClient()

# Initialize Models
anomaly_detector = AnomalyDetector()
severity_classifier = SeverityClassifier()

# Load models if they exist
if os.path.exists("src/models/anomaly_detector.pkl"):
    anomaly_detector.load()

if os.path.exists("src/models/severity_classifier.pkl"):
    severity_classifier.load()

# Initialize Engine
notification_service = NotificationService()
rule_engine = RuleEngine(anomaly_detector, severity_classifier, notification_service)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    location = data.get('location', '').strip()
    
    if not location:
        return jsonify({"error": "Location is required"}), 400

    # 1. Fetch Weather Data
    weather_data = weather_client.get_current_weather(location)
    
    if not weather_data or 'error' in weather_data:
        return jsonify({"error": f"Could not fetch weather for '{location}'"}), 404

    current = weather_data.get('current', {})
    loc_info = weather_data.get('location', {})
    
    temp = current.get('temp_c')
    condition = current.get('condition', {}).get('text')
    wind = current.get('wind_kph')
    humidity = current.get('humidity')
    lat = loc_info.get('lat')
    lon = loc_info.get('lon')

    weather_summary = {
        "condition": condition,
        "temp": temp,
        "wind": wind,
        "humidity": humidity,
        "lat": lat,
        "lon": lon
    }

    # 2. Check Seismic Activity
    seismic_info = []
    if lat is not None and lon is not None:
        try:
            seismic_data = seismic_client.get_recent_earthquakes(
                min_magnitude=3.5,
                lookback_hours=24,
                min_latitude=lat - 5,
                max_latitude=lat + 5,
                min_longitude=lon - 5,
                max_longitude=lon + 5
            )
            features = seismic_data.get('features', [])
            for feat in features[:3]:
                props = feat.get('properties', {})
                seismic_info.append({
                    "mag": props.get('mag'),
                    "place": props.get('place')
                })
        except Exception as e:
            print(f"Error fetching seismic data: {e}")

    # 3. Rule Engine Evaluation
    df_current = pd.DataFrame([{
        'temp': temp, 
        'wind': wind,
        'humidity': humidity,
        'time': pd.Timestamp.now()
    }])

    is_anomaly = False
    try:
        if hasattr(anomaly_detector, 'predict'):
             preds = anomaly_detector.predict(df_current)
             is_anomaly = bool(preds[0] == -1)
    except:
        pass
        
    severity = "Low"
    try:
        if is_anomaly and hasattr(severity_classifier, 'predict'):
            severity_pred = severity_classifier.predict(df_current)
            severity = severity_pred[0]
        elif is_anomaly:
            severity = "High"
    except:
        if is_anomaly: severity = "Medium"

    # Evaluate using rule engine (mainly for side effects like notifications)
    try:
         rule_engine.evaluate(df_current, context="weather")
    except:
         pass

    return jsonify({
        "location": loc_info.get('name', location),
        "region": loc_info.get('region', ''),
        "country": loc_info.get('country', ''),
        "weather": weather_summary,
        "seismic": seismic_info,
        "anomaly": is_anomaly,
        "severity": severity,
        "timestamp": time.time()
    })

PINS_FILE = 'pinned_cities.json'

@app.route('/api/pins', methods=['GET'])
def get_pins():
    if not os.path.exists(PINS_FILE):
        return jsonify([])
    try:
        with open(PINS_FILE, 'r') as f:
            return jsonify(json.load(f))
    except:
        return jsonify([])

@app.route('/api/pins', methods=['POST'])
def save_pins():
    try:
        data = request.json
        with open(PINS_FILE, 'w') as f:
            json.dump(data, f, indent=4)
        return jsonify({"status": "success"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', debug=True, port=5000)
