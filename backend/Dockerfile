# --------------------------
# Base lightweight image
# --------------------------
    FROM python:3.11-slim

    # Prevent Python from writing .pyc files + enable unbuffered logging
    ENV PYTHONDONTWRITEBYTECODE=1 \
        PYTHONUNBUFFERED=1
    
    WORKDIR /app
    
    # --------------------------
    # System dependencies (C/C++ libs + ffmpeg + OpenCV runtime)
    # --------------------------
    RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        ffmpeg \
        libgl1 \
        && rm -rf /var/lib/apt/lists/*
    
    # --------------------------
    # Copy and install Python deps in smaller groups
    # --------------------------
    COPY requirements.txt .
    
    # Upgrade pip first
    RUN pip install --no-cache-dir --upgrade pip
    
    # 1️⃣ Core numeric/scientific stack
    RUN pip install --no-cache-dir numpy==1.26.* pandas==2.*
    
    # 2️⃣ Vision / ML stack
    RUN pip install --no-cache-dir opencv-python-headless==4.* mediapipe==0.10.*
    
    # 3️⃣ Deep learning / AI analytics
    RUN pip install --no-cache-dir deepface==0.0.93
    
    # 4️⃣ Web framework and background worker deps
    RUN pip install --no-cache-dir Django==4.* djangorestframework==3.* celery redis pillow moviepy
    
    # --------------------------
    # Copy application source
    # --------------------------
    COPY . .
    
    EXPOSE 8000
    
    # --------------------------
    # Default command (Gunicorn for production)
    # --------------------------
    CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000"]
    