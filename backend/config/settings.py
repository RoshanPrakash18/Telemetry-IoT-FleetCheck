"""
Configuration settings for Fleet Predictive Maintenance Platform
"""
import os
from pathlib import Path

# Project paths
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = DATA_DIR / "models"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"
BACKEND_DIR = PROJECT_ROOT / "backend"
FRONTEND_DIR = PROJECT_ROOT / "frontend"

# Create directories if they don't exist
for dir_path in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR]:
    dir_path.mkdir(parents=True, exist_ok=True)

# Environment variables
ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
DEBUG = os.getenv("DEBUG", "true").lower() == "true"

# Database Configuration
POSTGRES_HOST = os.getenv("POSTGRES_HOST", "localhost")
POSTGRES_DB = os.getenv("POSTGRES_DB", "fleet_db")
POSTGRES_USER = os.getenv("POSTGRES_USER", "fleet_user")
POSTGRES_PASSWORD = os.getenv("POSTGRES_PASSWORD", "fleet_password")
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = os.getenv("REDIS_PORT", "6379")

DATABASE_URL = os.getenv("DATABASE_URL", f"postgresql://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:5432/{POSTGRES_DB}")
REDIS_URL = os.getenv("REDIS_URL", f"redis://{REDIS_HOST}:{REDIS_PORT}")

# AWS Configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
AWS_ACCESS_KEY_ID = os.getenv("AWS_ACCESS_KEY_ID")
AWS_SECRET_ACCESS_KEY = os.getenv("AWS_SECRET_ACCESS_KEY")
AWS_S3_BUCKET = os.getenv("AWS_S3_BUCKET", "fleet-predictive-maintenance")
AWS_TIMESTREAM_DATABASE = os.getenv("TIMESTREAM_DATABASE", "fleet_telemetry")
AWS_TIMESTREAM_TABLE = os.getenv("TIMESTREAM_TABLE", "vehicle_metrics")

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8000"))
API_VERSION = os.getenv("API_VERSION", "v1")
API_PREFIX = f"/api/{API_VERSION}"

# ML Configuration
ML_MODEL_ENDPOINT = os.getenv("ML_MODEL_ENDPOINT", "http://localhost:8000/predict")
ML_MODEL_VERSION = os.getenv("ML_MODEL_VERSION", "v1.0.0")
ML_THRESHOLD_ANOMALY = float(os.getenv("ML_THRESHOLD_ANOMALY", "0.85"))
ML_THRESHOLD_FAILURE = float(os.getenv("ML_THRESHOLD_FAILURE", "0.95"))

# Fleet Configuration
FLEET_SIZE = int(os.getenv("FLEET_SIZE", "500"))
UPDATE_INTERVAL_SECONDS = int(os.getenv("UPDATE_INTERVAL_SECONDS", "30"))
PREDICTION_HORIZON_DAYS = int(os.getenv("PREDICTION_HORIZON_DAYS", "30"))

# Monitoring & Alerting
GRAFANA_URL = os.getenv("GRAFANA_URL", "http://localhost:3000")
PROMETHEUS_URL = os.getenv("PROMETHEUS_URL", "http://localhost:9090")
ALERT_WEBHOOK_URL = os.getenv("ALERT_WEBHOOK_URL")

# Security
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-in-production")
API_KEY = os.getenv("API_KEY", "your-api-key")

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"

# Kafka Configuration
KAFKA_BOOTSTRAP_SERVERS = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "localhost:9092")
KAFKA_TOPIC_VEHICLE_DATA = os.getenv("KAFKA_TOPIC_VEHICLE_DATA", "vehicle-telemetry")
KAFKA_TOPIC_ALERTS = os.getenv("KAFKA_TOPIC_ALERTS", "fleet-alerts")

# Feature Engineering
FEATURE_WINDOW_SIZE = int(os.getenv("FEATURE_WINDOW_SIZE", "24"))  # hours
ANOMALY_DETECTION_WINDOW = int(os.getenv("ANOMALY_DETECTION_WINDOW", "5"))  # minutes
