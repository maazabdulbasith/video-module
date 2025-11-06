# Video Module — AI Interview Visual Analyzer
Django + DRF · Celery · Redis · MediaPipe · FER · React (Vite)

This module powers the video-based evaluation component of an AI interview system similar to auralyze.ai.
It analyzes a candidate’s expressions, eye contact, posture, engagement, and confidence from a recorded webcam response.
Audio analysis (Whisper) is implemented separately by another teammate.

---

## Features

- WebRTC video recording
- Upload `.webm` video to Django backend
- Asynchronous processing using Celery + Redis
- MediaPipe FaceMesh for posture and eye-contact estimation
- FER emotion recognition model
- Structured JSON metrics and feedback
- Frontend auto-polls for processing completion
- Supports merging with the audio module output

---

## Architecture Overview

Frontend (React + Vite)
    → POST /api/interviews/ (video upload)
        → Django stores file
            → Celery task runs video analysis
                → MediaPipe + FER extract metrics
                    → JSON stored in DB
    ← GET /api/interviews/<id>/ (polling)
        ← returns status + analysis JSON

Videos are saved in:
media/videos/<session_id>/

---

## Quick Start (Windows PowerShell)

### 1. Backend (Django API)

cd backend
python -m venv .venv
. .venv/Scripts/Activate.ps1
pip install -r requirements.txt

Create `.env` (if missing):

DJANGO_SECRET_KEY=dev-secret
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=*
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/1
CELERY_TASK_ALWAYS_EAGER=False

Run migrations and start the server:

python manage.py migrate
python manage.py runserver

Backend URL:
http://localhost:8000

---

### 2. Redis + Celery Worker (new terminals)

Start Redis (via Docker):

docker run -d -p 6379:6379 --name interview-redis redis:7

Start Celery worker:

cd backend
. .venv/Scripts/Activate.ps1
celery -A ai_video worker -l info --pool=solo

Note:
--pool=solo is required on Windows.

---

### 3. Frontend (React + Vite)

cd frontend
npm install
npm run dev

Frontend URL:
http://localhost:5173

Vite proxies:
 /api  →  http://localhost:8000

---

## API Endpoints

### Upload Video
POST /api/interviews/
Form-data:
video: <recording.webm>

Response:
{ "id": 2, "status": "processing" }

### Poll Interview Status
GET /api/interviews/<id>/

Example:

{
  "id": 2,
  "status": "completed",
  "result": { ... visual metrics ... }
}

---

## Media Storage

- Media root: backend/media/
- Videos saved under: media/videos/<session_id>/recording.webm
- Analysis results stored in DB under result_json

---

## Example Visual Output

{
  "visual_analysis": {
    "confidence_score": 5.04,
    "eye_contact_score": 0.27,
    "expression_score": 0,
    "posture_score": 9.81,
    "engagement_score": 0.16
  },
  "feedback": [
    "Maintain steadier eye contact.",
    "Use a broader range of natural facial expressions."
  ]
}

---

## Merging with the Audio Module

Final merged output example:

{
  "audio": {
    "transcript": "...",
    "clarity_score": 7.8,
    "pace_score": 6.4,
    "filler_words": ["um", "uh"]
  },
  "video": {
    "confidence_score": 5.04,
    "eye_contact_score": 0.27
  },
  "combined_scores": {
    "overall_score": 6.1
  },
  "feedback": [
    "Maintain steady eye contact.",
    "Reduce filler words."
  ]
}

Merging strategy:

- Weighted average of audio and video scores
- Merge and deduplicate feedback items
- Generate final overall score

---

## Troubleshooting

### Celery worker crashes on Windows
Use:
celery -A ai_video worker -l info --pool=solo

### Uploaded video shows "empty file"
Ensure the frontend uses:
- a chunksRef buffer
- Blob created inside mediaRecorder.onstop

### Status stuck on "processing"
Check Celery logs:
Task received...
Task succeeded...

### MediaPipe / FER errors
Install required packages:
pip install mediapipe
pip install fer

---

## Requirements

- Python 3.10+
- Node 18+
- Redis (Docker or local)
- FFmpeg (included via MediaPipe)
- Works on Windows, macOS, Linux

---

## License
Internal development module.
