#!/usr/bin/env python3
"""
Fleet Predictive Maintenance Platform - FastAPI Backend
Main application entry point
"""

import sys
import os
from pathlib import Path

# Add the project root directory to the Python path
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

import uvicorn
import pandas as pd
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager

from .config.settings import API_HOST, API_PORT, DEBUG, API_PREFIX, ENVIRONMENT
from .api.routes import health, vehicles, predictions, alerts, dashboard
from .api.middleware.LoggingMiddleware import LoggingMiddleware
from .api.middleware.RateLimitMiddleware import RateLimitMiddleware
from .api.middleware.metrics import PrometheusMiddleware
from .database.connection import engine, Base, get_db
from .services.scheduler import start_scheduler, stop_scheduler

# Debugging: Print sys.path to verify PYTHONPATH setup
print("sys.path:", sys.path)

app = FastAPI(title="Fleet Predictive Maintenance API")

@app.get("/")
async def root():
    return {"message": "Hello World"}

# Application metadata
APP_TITLE = "Fleet Predictive Maintenance Platform"
APP_VERSION = "1.0.0"
APP_DESCRIPTION = """
Enterprise-grade predictive maintenance platform for fleet operations.
Predicts vehicle failures 30 days in advance with 89% accuracy.
"""

# CORS configuration
ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:3001",
    "https://fleet-dashboard.company.com",
    "https://fleet-predictive-maintenance.vercel.app",
]

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management"""
    # Startup
    print("🚀 Starting Fleet Predictive Maintenance Platform...")
    
    # Initialize database
    Base.metadata.create_all(bind=engine)
    
    # Start background services
    start_scheduler()
    
    yield
    
    # Shutdown
    print("🛑 Shutting down...")
    stop_scheduler()

# Create FastAPI application
app = FastAPI(
    title=APP_TITLE,
    version=APP_VERSION,
    description=APP_DESCRIPTION,
    lifespan=lifespan,
    docs_url=f"{API_PREFIX}/docs",
    redoc_url=f"{API_PREFIX}/redoc",
    openapi_url=f"{API_PREFIX}/openapi.json",
)

# Add middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)
app.add_middleware(RateLimitMiddleware)
app.add_middleware(PrometheusMiddleware)

# Include routers
app.include_router(health.router, prefix=f"{API_PREFIX}/health", tags=["health"])
app.include_router(vehicles.router, prefix=f"{API_PREFIX}/vehicles", tags=["vehicles"])
app.include_router(predictions.router, prefix=f"{API_PREFIX}/predictions", tags=["predictions"])
app.include_router(alerts.router, prefix=f"{API_PREFIX}/alerts", tags=["alerts"])
app.include_router(dashboard.router, prefix=f"{API_PREFIX}/dashboard", tags=["dashboard"])

# Global exception handler
@app.exception_handler(HTTPException)
async def http_exception_handler(request, exc):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.detail,
            "status_code": exc.status_code,
            "path": str(request.url.path)
        }
    )

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint with API information"""
    return {
        "name": APP_TITLE,
        "version": APP_VERSION,
        "description": "Fleet Predictive Maintenance Platform API",
        "docs": f"{API_PREFIX}/docs",
        "health": f"{API_PREFIX}/health",
        "status": "operational"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": pd.Timestamp.now().isoformat(),
        "version": APP_VERSION,
        "environment": ENVIRONMENT
    }

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=API_HOST,
        port=API_PORT,
        reload=DEBUG,
        log_level="info" if DEBUG else "warning"
    )
