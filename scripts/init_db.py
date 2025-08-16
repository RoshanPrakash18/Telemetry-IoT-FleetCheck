#!/usr/bin/env python3
"""
Initialize database tables
"""
import os
import sys
from pathlib import Path

# Add project root to Python path
project_root = str(Path(__file__).resolve().parent.parent)
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from backend.database.connection import create_tables

def init_db():
    """Create all database tables"""
    print("Creating database tables...")
    create_tables()
    print("Database tables created successfully!")

if __name__ == '__main__':
    init_db()
