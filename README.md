# Real-Time Disaster Alert Agent

## Abstract
Emergency management agencies and local governments face critical challenges in delivering timely disaster warnings to at-risk populations due to fragmented data sources, delayed processing pipelines, and inconsistent alert prioritization. This project aims to develop a real-time disaster alert agent that continuously monitors multiple geophysical APIs (weather, seismic, flood), applies severity scoring and threat assessment, and generates prioritized, location-specific alerts with actionable recommendations.

## Initial Setup

### Prerequisites
- Python 3.8+
- pip

### Installation
1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

You can run the interactive glassmorphism web dashboard. Open a terminal and run:
```bash
python app.py
```
Then open your web browser and navigate to `http://127.0.0.1:5000/`. From there you can search for real-time disaster alerts, pin cities, and receive auto-updating critical notifications.

## Project Structure
- `app.py`: Flask web application server and API endpoints. 
- `static/`, `templates/`: UI files for the frontend web application.
- `src/`: Source code for the core agent.
  - `data/`: APIs and Data ingestion modules.
  - `models/`: ML models for anomaly detection and severity classification.
  - `engine/`: Alert generation and rule-based logic.
  - `utils/`: Helper functions and synthetic generation scripts.
- `tests/`: Unit and integration tests.

## Datasets utilized
- NOAA Global Historical Climatology Network
- CrisisBench
- USGS Earthquake Database
