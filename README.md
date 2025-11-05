# Video Module - Interview Analyzer

## Quick Start (Windows PowerShell)

1. Backend
```
cd backend
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt
# Copy env template
# If the `.env.example` file is not present, create `.env` with these keys:
# DJANGO_SECRET_KEY=change-me
# DJANGO_DEBUG=True
# DJANGO_ALLOWED_HOSTS=*
# DJANGO_DB_BACKEND=sqlite
# CELERY_BROKER_URL=redis://localhost:6379/0
# CELERY_RESULT_BACKEND=redis://localhost:6379/1
# CELERY_TASK_ALWAYS_EAGER=False
python manage.py migrate
python manage.py runserver
```

2. Redis + Celery worker (in new terminals)
```
# Start Redis (use Docker Desktop on Windows or local install)
# docker run -p 6379:6379 redis:7

# Start Celery
cd backend
. .venv/Scripts/Activate.ps1
celery -A ai_video worker -l info
```

3. Frontend (Vite)
```
cd frontend
npm install
npm run dev
# Vite proxies /api to http://localhost:8000
```

## API
- POST `/api/interviews/` form-data `video: <file.webm>` → `{ id, status }`
- GET `/api/interviews/<id>/` → `{ id, status, result | error_message }`

## Media
- Media root: `backend/media`
- Videos stored under `media/videos/<id>/recording.webm|.mp4`

## Notes
- Celery eager mode toggled via `CELERY_TASK_ALWAYS_EAGER` (False for real async)
- FER initialized with `mtcnn=False` to avoid TF dependency


