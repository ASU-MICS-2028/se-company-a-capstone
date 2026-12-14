# The backend image for the demo host (#113). The API, the SMS worker and the migrations all run from it.
# Build context: the repo root (deploy/compose.yaml), so /.dockerignore decides what gets in.
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .
# Run as a user with no rights, not as root.
RUN useradd --system --no-create-home twen
USER twen
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
