#!/usr/bin/env python3
"""
Simple setup script to run the IoT Project without Docker.
This script sets up SQLite database and runs backend and frontend.
"""

import os
import sys
import subprocess
import time
from pathlib import Path

def run_command(cmd, cwd=None, env=None, shell=True):
    """Run a command and print output."""
    print(f"Running: {cmd}")
    try:
        result = subprocess.run(
            cmd,
            cwd=cwd,
            env=env,
            shell=shell,
            capture_output=True,
            text=True
        )
        if result.returncode != 0:
            print(f"Error: {result.stderr}")
            return False
        print(result.stdout)
        return True
    except Exception as e:
        print(f"Exception: {e}")
        return False

def setup_backend():
    """Setup and run the backend with SQLite."""
    backend_dir = Path("backend")
    
    # Update .env for SQLite
    env_path = Path(".env")
    if env_path.exists():
        with open(env_path, 'r') as f:
            env_content = f.read()
        
        # Replace PostgreSQL with SQLite
        env_content = env_content.replace(
            "DATABASE_URL=postgresql://postgres:password@localhost:5432/iot_project",
            "DATABASE_URL=sqlite:///./iot_project.db"
        )
        
        # Comment out Redis since we won't use it for simple demo
        env_content = env_content.replace(
            "REDIS_URL=redis://localhost:6379",
            "# REDIS_URL=redis://localhost:6379  # Commented out for simple setup"
        )
        
        with open(env_path, 'w') as f:
            f.write(env_content)
    
    # Install Python dependencies
    print("\n=== Installing backend dependencies ===")
    if not run_command("pip install -r backend/requirements.txt"):
        return False
    
    # Create database directory
    os.makedirs("data", exist_ok=True)
    
    # Run database migrations
    print("\n=== Setting up database ===")
    
    # Create a simple Python script to initialize SQLite database
    init_db_script = """
import sys
sys.path.insert(0, 'backend')

from app.db import Base, engine

# Create all tables
Base.metadata.create_all(engine)
print("Database tables created successfully!")
"""
    
    with open("init_db.py", "w") as f:
        f.write(init_db_script)
    
    if not run_command("python init_db.py"):
        return False
    
    # Run backend server
    print("\n=== Starting backend server ===")
    backend_cmd = "cd backend && uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"
    
    # Run in background
    backend_proc = subprocess.Popen(
        backend_cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait a bit for backend to start
    time.sleep(5)
    
    return backend_proc

def setup_frontend():
    """Setup and run the frontend."""
    frontend_dir = Path("frontend")
    
    # Check if node_modules exists
    if not (frontend_dir / "node_modules").exists():
        print("\n=== Installing frontend dependencies ===")
        if not run_command("npm install", cwd="frontend"):
            return False
    
    # Run frontend server
    print("\n=== Starting frontend server ===")
    frontend_cmd = "cd frontend && npm run dev"
    
    # Run in background
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    return frontend_proc

def setup_simulator():
    """Setup the Python simulator."""
    print("\n=== Setting up Python simulator ===")
    
    # Install client dependencies
    client_dir = Path("client/python")
    if client_dir.exists():
        if not run_command("pip install -e client/python"):
            print("Warning: Could not install client dependencies")
        else:
            print("Simulator installed. You can run: iot-sim --node esp32 --count 5 --dry-run")
    
    return True

def main():
    """Main function to setup and run the project."""
    print("=" * 60)
    print("IoT Project - Simple Setup Script")
    print("Built by: Anuj Tiwari and Anwesh Patnaik")
    print("=" * 60)
    
    try:
        # Setup backend
        backend_proc = setup_backend()
        if not backend_proc:
            print("Failed to setup backend")
            return 1
        
        # Setup simulator
        setup_simulator()
        
        # Setup frontend
        frontend_proc = setup_frontend()
        if not frontend_proc:
            print("Failed to setup frontend")
            backend_proc.terminate()
            return 1
        
        print("\n" + "=" * 60)
        print("Project is running!")
        print("Backend API: http://localhost:8000")
        print("Backend Docs: http://localhost:8000/docs")
        print("Frontend Dashboard: http://localhost:3000")
        print("\nPress Ctrl+C to stop all servers")
        print("=" * 60)
        
        # Keep script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down servers...")
            backend_proc.terminate()
            frontend_proc.terminate()
            print("Servers stopped.")
            
    except Exception as e:
        print(f"Error: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())