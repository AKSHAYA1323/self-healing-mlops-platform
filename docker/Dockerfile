# ─────────────────────────────────────────────────────────────
#  DeepVision Crowd Monitor – Production Dockerfile
# ─────────────────────────────────────────────────────────────
FROM python:3.10-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# ── Install backend dependencies first (fast layer cache) ──
COPY docker/requirements.docker.txt requirements.txt
RUN pip install --no-cache-dir --retries 5 --timeout 60 --trusted-host pypi.org --trusted-host files.pythonhosted.org --upgrade pip && \
    pip install --no-cache-dir --retries 5 --timeout 60 --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt

# ── Install PyTorch & TorchVision from PyPI (files.pythonhosted.org) ──
RUN pip install --no-cache-dir --retries 5 --timeout 180 --trusted-host pypi.org --trusted-host files.pythonhosted.org torch==2.5.1 torchvision==0.20.1

# ── Copy project source ──
COPY pytest.ini .
COPY backend/   backend/
COPY src/       src/
COPY models/    models/
COPY tests/     tests/
COPY frontend/  frontend/

RUN mkdir -p logs

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "8000"]
