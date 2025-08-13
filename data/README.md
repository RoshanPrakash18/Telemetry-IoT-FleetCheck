# Data Directory

This directory contains all data-related assets for the predictive maintenance platform.

## Structure
- `raw/`: Raw telemetry data from vehicles
- `processed/`: Cleaned and feature-engineered datasets
- `models/`: Trained ML models and artifacts
- `schemas/`: Data schemas and validation rules
- `synthetic/`: Synthetic data generators for testing

## Dataset Information

### Primary Dataset: IoT Vehicle Telemetry
**Source**: Kaggle - IoT Telemetry Data for Vehicle Tracking
**URL**: https://www.kaggle.com/datasets/andradaolteanu/iot-telemetry-data
**Size**: 2.3M+ records across 6 months
**Features**: 20+ sensor metrics per vehicle

### Key Metrics Tracked
- Engine temperature, oil pressure, RPM
- GPS coordinates, speed, fuel consumption
- Brake wear, tire pressure, battery voltage
- Diagnostic trouble codes (DTCs)
- Driver behavior metrics

### Data Schema
```json
{
  "vehicle_id": "string",
  "timestamp": "datetime",
  "engine_temp": "float",
  "oil_pressure": "float",
  "rpm": "integer",
  "speed": "float",
  "fuel_level": "float",
  "latitude": "float",
  "longitude": "float",
  "brake_wear": "float",
  "tire_pressure": "float",
  "battery_voltage": "float",
  "dtc_codes": "array",
  "driver_score": "float"
}
```

## Usage
```bash
# Download and setup dataset
python scripts/download_dataset.py

# Generate synthetic test data
python scripts/generate_test_data.py

# Validate data quality
python scripts/validate_data.py
