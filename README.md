# AI Interview Visual Analysis Module

This project provides a visual-only interview analysis module inspired by Auralyze.ai. It evaluates visual signals (confidence, eye contact, expressions, posture, engagement) from a recorded video. Audio/text analysis is handled separately.

## Stack
- Backend: Django + Django REST Framework, Celery, PostgreSQL, Redis
- ML: OpenCV, MediaPipe (FaceMesh, Pose), FER (for emotions)
- Frontend: React (webcam recording via MediaRecorder API)
- Orchestration: Docker + docker-compose

## Architecture
```
video-module/
├── backend/ (Django + DRF + Celery + ML)
├── frontend/ (React)
├── docker-compose.yml
└── README.md
```

## Key Features
- POST /api/interviews/: upload a recorded video (multipart)
- Background Celery task runs visual analysis and stores results
- GET /api/interviews/{id}/: retrieve status + JSON results
- Media stored under /media/videos/

## Quick Start
1) Build and start
```
docker-compose up --build
```

2) Access services
- Backend API: http://localhost:8000
- Frontend UI: http://localhost:3000

3) Environment
- Create `backend/.env` with the variables shown below (or ensure your deployment injects them):
```
DJANGO_SECRET_KEY=dev-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=*
POSTGRES_DB=ai_video
POSTGRES_USER=ai_user
POSTGRES_PASSWORD=ai_password
POSTGRES_HOST=db
POSTGRES_PORT=5432
REDIS_URL=redis://redis:6379/0
MEDIA_ROOT=/app/media
MEDIA_URL=/media/
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/1
```

## Environment
Backend uses `.env` file in `backend/` directory. A default one is provided in this repo. Update as needed.

## Development Notes
- Sampling rate ~3–5 fps with motion-based frame filtering (OpenCV)
- MediaPipe FaceMesh + Pose for landmarks and simple gaze/posture heuristics
- FER for emotion classification
- Results persisted in `InterviewSession.result` (JSONField)

## API
- POST `/api/interviews/` (multipart form with `video`): returns `{ id, status }`
- GET `/api/interviews/{id}/`: returns `{ id, status, result, error_message }`

## License
MIT


