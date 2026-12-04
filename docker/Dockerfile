# ─────────────────────────────────────────────────────────────
#  DeepVision Crowd Monitor – Production Dockerfile
# ─────────────────────────────────────────────────────────────
FROM python:3.10-slim AS base

# Prevent Python from writing .pyc files and enable unbuffered stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# System dependencies required by OpenCV and scipy
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        libgl1 libglib2.0-0 libsm6 libxext6 libxrender1 curl && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# ── Install Python dependencies first (layer cache) ──
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir pytest httpx

# ── Copy project source ──
COPY pytest.ini .
COPY backend/   backend/
COPY src/       src/
COPY models/    models/
COPY tests/     tests/
COPY frontend/  frontend/

RUN mkdir -p logs

# ── Expose the API port ──
EXPOSE 8000

# ── Health-check built into the image ──
HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# ── Start the FastAPI server ──
CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]

