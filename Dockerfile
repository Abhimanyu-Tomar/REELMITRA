# ReelMitra backend: one image, two Railway services.
#   API:    PROCESS=api (default)  → uvicorn on $PORT
#   Worker: PROCESS=worker         → makes reels, replies, insights, publishes
FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PIP_DISABLE_PIP_VERSION_CHECK=1
WORKDIR /srv
COPY backend/requirements.txt backend/requirements.txt
RUN pip install -r backend/requirements.txt
COPY engine engine
COPY backend backend
WORKDIR /srv/backend
CMD ["sh", "-c", "if [ \"$PROCESS\" = worker ]; then exec python -m app.worker; else exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}; fi"]
