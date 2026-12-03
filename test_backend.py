#!/usr/bin/env python3
"""
Test if backend can run with minimal setup.
"""

import os
import sys
from pathlib import Path

# Add backend to path
sys.path.insert(0, str(Path("backend").absolute()))

# Set environment variables for SQLite
os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["SECRET_KEY"] = "test-secret-key-for-demo-only"
os.environ["ALLOWED_ORIGINS"] = "http://localhost:3000"
os.environ["ENVIRONMENT"] = "development"

try:
    # Try to import and create database
    print("Testing backend setup...")
    
    from app.db import Base, engine
    
    # Create tables
    Base.metadata.create_all(engine)
    print("✓ Database tables created successfully!")
    
    # Try to import main app
    from app.main import app
    print("✓ FastAPI app imported successfully!")
    
    # Check some routes
    print("\nAvailable routes:")
    for route in app.routes:
        if hasattr(route, 'path'):
            print(f"  - {route.path}")
    
    print("\n✓ Backend setup test passed!")
    print("\nTo run the backend:")
    print("  cd backend")
    print('  uvicorn app.main:app --reload --host 0.0.0.0 --port 8000')
    
except ImportError as e:
    print(f"✗ Import error: {e}")
    print("\nPlease install dependencies first:")
    print("  pip install -r backend/requirements.txt")
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()