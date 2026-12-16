# The backend image for the demo host (#113). The API, the SMS worker and the migrations all run from it.
# Build context: the repo root (deploy/compose.yaml), so /.dockerignore decides what gets in.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
# The learned wait model (#9), read once at start-up by app/predictor.py.
COPY intelligence/models/wait_gbm.joblib intelligence/models/wait_gbm.json models/
# One thread: the model answers a whole queue in one call, and extra threads only add start-up time per call.
ENV TWEN_WAIT_MODEL_DIR=/app/models OMP_NUM_THREADS=1
# Run as a user with no rights, not as root.
RUN useradd --system --no-create-home twen
USER twen
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
