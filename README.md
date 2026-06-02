# AI-Based Elderly Fall Detection and Automatic Alert System

This project is a complete, production-style Final Year Project that performs real-time elderly fall detection using a webcam feed, MediaPipe Pose, and a lightweight rule-based engine. When a fall is detected, the system captures evidence, stores the event, and sends an email alert with the screenshot attached.

## Purpose and Overview

The goal is to provide a cost-effective, CPU-friendly monitoring solution for elderly care environments. It demonstrates a full pipeline: video ingestion -> pose estimation -> rule-based detection -> alerting -> analytics dashboard.

Key outcomes:
- Detect falls in real time from a live webcam stream.
- Capture and store evidence for review.
- Notify caregivers via email.
- Provide a web dashboard for monitoring, alerts, and history.

## Core Features

- Real-time webcam monitoring (MJPEG stream)
- MediaPipe pose estimation with overlay
- Rule-based fall detection with confidence scoring
- Cooldown timer to avoid duplicate alerts
- Email (SMTP) alerts with evidence images
- SQLite + SQLAlchemy event and system logging
- FastAPI REST APIs + WebSocket channels
- React + Vite + Tailwind dashboard with live monitoring and history
- CSV export, filters, and browser sound alarm
- Dockerized deployment support

## System Architecture

```text
Webcam Feed
  -> Pose Detection (MediaPipe)
  -> Landmark Analysis
  -> Fall Detection Engine (Rules + Confidence)
  -> Alert Trigger (Email + Dashboard)
  -> Database Logging (fall_events + system_logs)
  -> Dashboard Visualization (React)
```

## Tech Stack

- Backend: Python, FastAPI
- CV/AI: OpenCV, MediaPipe Pose
- Database: SQLite + SQLAlchemy ORM
- Notifications: Email (SMTP)
- Frontend: React + Vite + TailwindCSS
- Realtime: WebSockets + MJPEG stream
- DevOps: Docker + docker-compose

## Project Structure and File Responsibilities

```text
.
|-- backend/
|   |-- app/
|   |   |-- alerts/
|   |   |   |-- email_service.py         # SMTP email alerts with screenshot attachments
|   |   |-- api/
|   |   |   |-- routes.py                # REST API endpoints and websocket handlers
|   |   |   |-- websocket_manager.py     # WebSocket connection and push helpers
|   |   |-- camera/
|   |   |   |-- stream_processor.py      # Main video loop, detection trigger, alert dispatch
|   |   |-- database/
|   |   |   |-- base.py                  # SQLAlchemy base and metadata
|   |   |   |-- models.py                # ORM models: fall_events, system_logs
|   |   |   |-- session.py               # DB session factory and init
|   |   |   |-- crud.py                  # Data access helpers
|   |   |-- detection/
|   |   |   |-- fall_detector.py         # Rule-based detection and confidence scoring
|   |   |-- pose/
|   |   |   |-- pose_estimator.py         # MediaPipe pose inference and overlay
|   |   |-- utils/
|   |   |   |-- config.py                # App settings, .env mapping
|   |   |   |-- helpers.py               # Utility helpers (time, paths)
|   |   |   |-- schemas.py               # Pydantic schemas for API responses
|   |   |   |-- logger.py                # Logging configuration
|   |   |-- main.py                      # FastAPI app setup and lifespan
|-- frontend/
|   |-- src/
|   |   |-- api/
|   |   |   |-- client.js                # Axios API client + WebSocket URL helper
|   |   |-- components/
|   |   |   |-- Layout.jsx               # Main layout + alert toast UI
|   |   |   |-- LiveFeedCard.jsx         # MJPEG stream display
|   |   |   |-- StatCard.jsx             # Dashboard stat card
|   |   |   |-- SectionTitle.jsx         # Page header component
|   |   |-- context/
|   |   |   |-- AlertContext.jsx         # WebSocket state + alert audio
|   |   |-- pages/
|   |   |   |-- DashboardPage.jsx        # Stats, charts, and recent events
|   |   |   |-- LiveMonitoringPage.jsx   # Live stream and current status
|   |   |   |-- FallHistoryPage.jsx      # History table + CSV export
|   |   |   |-- SystemStatusPage.jsx     # Health, logs, and test alert button
|   |   |-- App.jsx                      # Routes and page shell
|   |   |-- main.jsx                     # React entry
|-- docker/
|   |-- backend.Dockerfile
|   |-- frontend.Dockerfile
|-- screenshots/                          # Saved evidence frames
|-- logs/                                 # Application log output
|-- requirements.txt
|-- docker-compose.yml
|-- .env
|-- .env.example
```

## How the Backend Works

1. `main.py` starts FastAPI and initializes the database.
2. `VideoProcessingService` in `stream_processor.py` starts the camera loop.
3. Each frame is processed by `PoseEstimator` -> `FallDetector`.
4. When a fall is detected:
   - A screenshot is saved.
   - `EmailAlertService` sends an email with the image attached.
   - The event is logged to the database.
   - A realtime WebSocket alert is pushed to the dashboard.

## How the Frontend Works

1. The React app connects to REST endpoints for stats and history.
2. WebSockets provide realtime alerts and live status.
3. The dashboard shows:
   - Total falls, alerts sent, confidence trend
   - Live status
   - Alert toasts and recent events
4. The system status page allows a test email alert.

## API Endpoints

### REST

- `GET /health` - Health status and uptime
- `GET /status` - Live detection state snapshot
- `GET /stats` - Aggregated stats for dashboard cards
- `GET /events` - Paginated fall event list
- `GET /events/export` - CSV export for history
- `GET /logs` - Recent system logs
- `GET /stream` - MJPEG video stream
- `POST /test-alert` - Send a test email alert

### WebSockets

- `WS /ws/alerts` - Realtime fall alerts
- `WS /ws/live-status` - Realtime status updates

## Database Schema

### fall_events

- `id`
- `timestamp`
- `confidence_score`
- `screenshot_path`
- `alert_sent`
- `notes`

### system_logs

- `id`
- `event_type`
- `message`
- `timestamp`

## Configuration (.env)

Required settings for email alerting:
- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USER`
- `SMTP_PASSWORD`
- `SMTP_USE_TLS` or `SMTP_USE_SSL`
- `EMAIL_SENDER`
- `EMAIL_RECIPIENTS` (comma-separated)
- `EMAIL_SUBJECT_PREFIX`

Core detection tuning:
- `CAMERA_INDEX`
- `ANGLE_HORIZONTAL_THRESHOLD`
- `HEAD_DROP_VELOCITY_THRESHOLD`
- `MOTION_VELOCITY_THRESHOLD`
- `INACTIVITY_SECONDS`
- `COOLDOWN_SECONDS`
- `MIN_FALL_CONFIDENCE`

Frontend API base:
- `VITE_API_BASE_URL`

## Local Setup

### 1) Clone and configure

```bash
git clone <repo-url>
cd AI-Based-Elderly-Fall-Detection-and-Automatic-Alert-System
cp .env.example .env
```

### 2) Backend setup

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux/Mac
source .venv/bin/activate

pip install -r requirements.txt
cd backend
uvicorn app.main:app --reload
```

Backend runs at `http://localhost:8000`.

### 3) Frontend setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://localhost:5173`.

## Email (SMTP) Setup

1. Fill `SMTP_HOST`, `SMTP_PORT`, `SMTP_USER`, `SMTP_PASSWORD`.
2. Choose `SMTP_USE_TLS=true` (port 587) or `SMTP_USE_SSL=true` (port 465).
3. Set `EMAIL_SENDER` and `EMAIL_RECIPIENTS`.
4. Optional: customize `EMAIL_SUBJECT_PREFIX` and `ALERT_MESSAGE_PREFIX`.
5. Use `POST /test-alert` or the dashboard System Status page to test.

## Presentation and Viva Notes

Use this section to explain the project during a presentation or viva:

- Problem statement: Falls are a leading cause of injury in older adults. Manual monitoring is expensive and inconsistent.
- Solution: A real-time computer vision system that detects falls and alerts caregivers automatically.
- Pipeline: Webcam -> Pose estimation -> Rules -> Alert -> Dashboard.
- Key innovation: Lightweight, CPU-friendly rule-based detection using pose features instead of heavy deep learning.
- Evidence: Screenshot stored and attached to email alerts for verification.
- Evaluation: Confidence score quantifies detection certainty; cooldown prevents spam.
- Practical impact: Low-cost monitoring for homes, clinics, and elderly care facilities.

## Troubleshooting

- If the frontend shows 404 for `/stats`, check that FastAPI is running on the configured port.
- If alerts are not received, verify SMTP credentials and firewall rules.
- If webcam fails to open, adjust `CAMERA_INDEX` and check camera permissions.

## Future Improvements

- Multi-camera support
- Mobile push notifications (FCM)
- Caregiver SMS/WhatsApp integrations
- Hybrid model-assisted anomaly detection
- User roles and authentication
- PostgreSQL for multi-site deployments
