#!/usr/bin/env python3
"""
Simple script to run the backend server.
"""

import os
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
os.chdir(ROOT_DIR)

# Add backend to path
sys.path.insert(0, str(ROOT_DIR / "backend"))

try:
    print("Starting IoT Project Backend...")
    print("Built by: Anuj Tiwari and Anwesh Patnaik")
    print("=" * 50)
    
    # Import app
    from app.main import app
    print("[OK] FastAPI app loaded")
    
    # Print available routes
    print("\nAvailable routes:")
    for route in app.routes:
        if hasattr(route, 'path'):
            methods = getattr(route, 'methods', ['GET'])
            print(f"  {route.path} [{', '.join(methods)}]")
    
    print("\n" + "=" * 50)
    print("Starting server on http://localhost:8000")
    print("API Documentation: http://localhost:8000/docs")
    print("Press Ctrl+C to stop")
    print("=" * 50)
    
    # Run server
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
    
except ImportError as e:
    print(f"[ERROR] Import error: {e}")
    print("\nMissing dependencies. Try installing:")
    print("  pip install -r backend/requirements.txt")
    raise
except Exception as e:
    print(f"[ERROR] Error: {e}")
    import traceback
    traceback.print_exc()
    raise