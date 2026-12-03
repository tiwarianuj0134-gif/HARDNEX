#!/usr/bin/env python3
"""
IoT Predictive Maintenance Platform - Project Demonstration
Built by: Anuj Tiwari and Anwesh Patnaik
"""

import os
import sys
from pathlib import Path

def print_section(title):
    print("\n" + "=" * 60)
    print(title)
    print("=" * 60)

def show_project_structure():
    print_section("PROJECT STRUCTURE")
    
    structure = {
        "backend/": "FastAPI service with anomaly detection ML",
        "  app/": "Application code",
        "    models/": "SQLAlchemy database models",
        "    routes/": "API endpoints",
        "    services/": "Business logic",
        "    schemas/": "Pydantic validation schemas",
        "  requirements.txt": "Python dependencies",
        "  tests/": "Unit and integration tests",
        
        "frontend/": "Next.js 16 dashboard",
        "  app/": "Next.js app router pages",
        "  components/": "React components",
        "  lib/": "Utility functions",
        "  public/": "Static assets",
        "  package.json": "Node.js dependencies",
        
        "client/": "Developer tools",
        "  python/": "Python SDK and simulator",
        "  go/": "Go CLI for operations",
        
        "firmware/": "Microcontroller code",
        "  esp32/": "ESP32 gateway firmware",
        "  stm32_blackpill/": "STM32 vibration analysis",
        "  arduino_nano/": "Arduino Nano sensor bridge",
        "  pico_w/": "Raspberry Pi Pico 2W ambient monitor",
        
        "hardware/": "Electronics design",
        "  schematics/": "Circuit diagrams",
        "  pcb/": "Printed circuit board designs",
        "  bom/": "Bill of materials",
        
        "edge/": "Rust edge gateway",
        "  src/": "Rust source code",
        "  Cargo.toml": "Rust dependencies",
        
        "infra/": "Infrastructure",
        "  docker-compose.yml": "Service definitions",
        "  monitoring/": "Prometheus & Grafana",
        "  sql/": "Database scripts",
    }
    
    for path, desc in structure.items():
        print(f"{path:30} {desc}")

def show_technical_specs():
    print_section("TECHNICAL SPECIFICATIONS")
    
    specs = [
        ("Backend Framework", "FastAPI (Python 3.12)"),
        ("Frontend Framework", "Next.js 16 with TypeScript"),
        ("Database", "PostgreSQL 15 with TimescaleDB"),
        ("Cache", "Redis 7"),
        ("Machine Learning", "Scikit-learn Isolation Forest"),
        ("Real-time Communication", "WebSocket"),
        ("Authentication", "JWT with optional 2FA"),
        ("Containerization", "Docker & Docker Compose"),
        ("Monitoring", "Prometheus & Grafana"),
        ("Programming Languages", "Python, JavaScript/TypeScript, Rust, C++, C, MicroPython"),
    ]
    
    for item, value in specs:
        print(f"{item:25} {value}")

def show_features():
    print_section("KEY FEATURES")
    
    features = [
        "Real-time sensor monitoring (4 node types)",
        "Machine learning anomaly detection",
        "Automated alert system with notifications",
        "Maintenance scheduling and ticketing",
        "Role-based access control",
        "Audit logging of all changes",
        "Edge computing with offline data spooling",
        "RESTful API with OpenAPI documentation",
        "Responsive web dashboard",
        "Python SDK and Go CLI tools",
        "Complete hardware design documentation",
        "Simulator for testing without hardware",
    ]
    
    for i, feature in enumerate(features, 1):
        print(f"{i:2}. {feature}")

def show_sensor_nodes():
    print_section("SENSOR NODES")
    
    nodes = [
        ("ESP32 Gateway", "11 sensors: temperature, humidity, pressure, gas, sound, distance, current, voltage, RPM, light, motion"),
        ("STM32 BlackPill", "MPU6050 accelerometer/gyro, 100Hz sampling, real-time FFT for vibration analysis"),
        ("Arduino Nano", "BME280 (temp/humidity/pressure), LDR light sensor, FC-28 soil moisture"),
        ("Raspberry Pi Pico 2W", "BME280, LDR, OLED display, Wi-Fi direct to API"),
    ]
    
    for node, sensors in nodes:
        print(f"• {node}:")
        print(f"  {sensors}")

def show_ml_implementation():
    print_section("MACHINE LEARNING IMPLEMENTATION")
    
    ml_details = [
        ("Algorithm", "Isolation Forest (unsupervised)"),
        ("Training", "On historical normal operation data"),
        ("Inference", "Real-time on each incoming reading"),
        ("Features", "Multi-dimensional sensor readings"),
        ("Output", "Anomaly score (0-1) and binary classification"),
        ("Threshold", "Configurable (default: 0.7 for warning, 0.85 for critical)"),
        ("Retraining", "Periodic with new normal data"),
        ("Explainability", "Feature contribution analysis"),
    ]
    
    for item, detail in ml_details:
        print(f"{item:15} {detail}")

def show_how_to_run():
    print_section("HOW TO RUN THE PROJECT")
    
    instructions = [
        ("With Docker (Recommended)", "1. Install Docker Desktop\n  2. Run: make dev\n  3. Access: http://localhost:3000"),
        ("Backend Only", "1. Install Python 3.12+\n  2. pip install -r backend/requirements.txt\n  3. uvicorn app.main:app --reload"),
        ("Frontend Only", "1. Install Node.js 18+\n  2. npm install\n  3. npm run dev"),
        ("Simulator Only", "1. pip install -e client/python\n  2. iot-sim --node esp32 --count 20 --dry-run"),
        ("Go CLI", "1. Install Go 1.24+\n  2. go build -o iotctl ./cmd/iotctl\n  3. ./iotctl status"),
    ]
    
    for method, steps in instructions:
        print(f"\n{method}:")
        print(steps)

def show_academic_components():
    print_section("ACADEMIC PROJECT COMPONENTS")
    
    components = [
        ("Software Engineering", "Full-stack development, API design, database schema, testing"),
        ("IoT Systems", "Hardware-software integration, sensor networks, real-time data processing"),
        ("Machine Learning", "Anomaly detection algorithm, feature engineering, model deployment"),
        ("Cloud Computing", "Microservices architecture, containerization, scaling strategies"),
        ("User Interface", "Dashboard design, data visualization, responsive web design"),
        ("Security", "Authentication, authorization, data encryption, audit trails"),
        ("Documentation", "Technical specifications, API documentation, user manuals"),
        ("Project Management", "Version control, issue tracking, milestone planning"),
    ]
    
    for component, details in components:
        print(f"• {component}: {details}")

def main():
    print("\n" + "=" * 60)
    print("IOT PREDICTIVE MAINTENANCE PLATFORM")
    print("College Project Submission")
    print("Built by: Anuj Tiwari and Anwesh Patnaik")
    print("Academic Year: 2024-2025")
    print("=" * 60)
    
    show_project_structure()
    show_technical_specs()
    show_features()
    show_sensor_nodes()
    show_ml_implementation()
    show_how_to_run()
    show_academic_components()
    
    print_section("NEXT STEPS")
    print("1. Read DEMONSTRATION.md for detailed running instructions")
    print("2. Check README.md for project overview")
    print("3. Review details.md for comprehensive documentation")
    print("4. Run 'make dev' to start with Docker (requires Docker Desktop)")
    print("5. Use 'iot-sim' to test without hardware")
    
    print("\nFor college submission, focus on:")
    print("- Architecture and design decisions")
    print("- Machine learning implementation")
    print("- Real-time data pipeline")
    print("- Hardware-software integration")
    print("- User interface design")
    
    print("\n" + "=" * 60)

if __name__ == "__main__":
    main()