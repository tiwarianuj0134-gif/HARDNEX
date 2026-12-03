# IoT Predictive Maintenance Platform - Demonstration Guide

**Built by:** Anuj Tiwari and Anwesh Patnaik  
**Academic Year:** 2024-2025

## Project Overview

This is a complete IoT predictive maintenance platform with:
- Four sensor nodes (ESP32, STM32, Arduino Nano, Raspberry Pi Pico 2W)
- Real-time data pipeline with anomaly detection
- Web dashboard for monitoring
- Alert system with notifications
- Maintenance scheduling and ticketing

## Project Structure

```
iot-project/
├── backend/          FastAPI service (Python 3.12) - API server
├── frontend/         Next.js 16 dashboard - Web interface
├── client/           Python SDK and Go CLI - Tools for developers
├── firmware/         Microcontroller code for all 4 nodes
├── hardware/         Schematics, wiring guides, PCB designs
├── edge/             Rust gateway for offline data spooling
├── infra/            Docker Compose, monitoring, SQL scripts
```

## How to Run the Project (Full Setup)

### Prerequisites
1. **Docker Desktop** - For running the full stack
2. **Python 3.12+** - For backend and simulator
3. **Node.js 18+** - For frontend
4. **Git** - For cloning the repository

### Quick Start with Docker (Recommended)

```bash
# 1. Clone and navigate to project
git clone <repository-url>
cd iot-project

# 2. Create environment file
cp .env.example .env

# 3. Start the full stack
make dev
```

The services will be available at:
- **Dashboard:** http://localhost:3000
- **API Server:** http://localhost:8000
- **API Documentation:** http://localhost:8000/docs
- **Database:** PostgreSQL on port 5432
- **Redis Cache:** Port 6379

### Running Without Hardware (Simulator)

Even without physical hardware, you can test the entire system using the simulator:

```bash
# Install the Python SDK
pip install -e client/python

# Run simulator to generate sensor data
iot-sim --node esp32 --count 20 --dry-run

# Send simulated data to the running API
iot-sim --node esp32 --fault bearing --count 60 --interval 1 --api-url http://localhost:8000 --api-key <device-key>
```

### Running Components Individually

#### 1. Backend API (FastAPI)
```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Frontend Dashboard (Next.js)
```bash
cd frontend
npm install
npm run dev
```

#### 3. Python SDK and Simulator
```bash
cd client/python
pip install -e .
iot-sim --help
```

#### 4. Go CLI Tool
```bash
cd client/go
go build -o iotctl ./cmd/iotctl
./iotctl --help
```

## Key Features Demonstrated

### 1. Real-time Sensor Monitoring
- Four different node types with specific sensor configurations
- Real-time data streaming to dashboard
- Historical data visualization

### 2. Machine Learning Anomaly Detection
- Isolation Forest algorithm for unsupervised anomaly detection
- Real-time scoring of incoming sensor readings
- Automatic alert generation for abnormal patterns

### 3. Alert and Notification System
- Configurable alert rules
- Email, SMS, and webhook notifications
- Integration with Slack, Discord, and Teams

### 4. Maintenance Workflow
- Ticket creation from alerts
- Maintenance scheduling
- Priority-based assignment
- Audit logging

### 5. Edge Computing
- Rust-based edge gateway
- Disk spooling during network outages
- Guaranteed data delivery

## Sample Data and Testing

The project includes a simulator that can generate realistic sensor data for all four node types:

```python
# Example Python code using the SDK
from iot_client import IoTProjectClient

client = IoTProjectClient("http://localhost:8000", api_key="device-key")

# Send a reading
reading = {
    "device_id": "esp32-node-1",
    "temperature": 24.5,
    "humidity": 45.2,
    "vibration": 0.12,
    "current": 2.3
}

response = client.send_reading(reading)
print(f"Anomaly score: {response['anomaly_score']}")
print(f"Is anomaly: {response['is_anomaly']}")
```

## Hardware Implementation

The platform supports four physical nodes:

1. **ESP32 Gateway** - Primary node with 11 sensors
2. **STM32 BlackPill** - Vibration analysis with FFT
3. **Arduino Nano** - Auxiliary sensor bridge
4. **Raspberry Pi Pico 2W** - Ambient monitoring with OLED display

All firmware is included in the `firmware/` directory with complete build instructions.

## College Project Components

This project demonstrates:

1. **Full-stack Development** - Complete web application with backend API
2. **IoT Integration** - Multiple microcontroller platforms
3. **Machine Learning** - Real-time anomaly detection
4. **Database Design** - SQL schema for time-series data
5. **System Architecture** - Microservices with edge computing
6. **UI/UX Design** - Responsive dashboard
7. **Documentation** - Complete technical documentation

## Troubleshooting

### Common Issues

1. **Port conflicts** - Ensure ports 3000, 8000, 5432, 6379 are available
2. **Database connection** - Check PostgreSQL is running for Docker setup
3. **Python dependencies** - Use virtual environment for backend
4. **Node.js version** - Requires Node.js 18 or higher

### Getting Help

- Check the `docs/` directory for detailed documentation
- Review `backend/README.md` and `frontend/README.md`
- Examine the API documentation at http://localhost:8000/docs when running

## Conclusion

This IoT predictive maintenance platform is a comprehensive college project that demonstrates modern software engineering practices, IoT integration, and machine learning applications. The project is production-ready with complete documentation and can be extended with additional sensors or analysis algorithms.

For the college submission, focus on:
- The architecture diagram and design decisions
- The machine learning implementation for anomaly detection
- The real-time data pipeline
- The hardware-software integration
- The user interface and user experience design