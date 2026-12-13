FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DATA_DIR=/data \
    FRONTEND_DIR=/app/frontend

WORKDIR /app

# Python wheels only: PDF text shaping (HarfBuzz) and fonts are bundled, no system packages needed.
COPY backend/requirements.txt backend/constraints.txt /app/backend/
RUN pip install -r /app/backend/requirements.txt -c /app/backend/constraints.txt
# Optional scale-out backends (PostgreSQL, Redis, RQ): docker compose -f docker-compose.yml -f deploy/docker-compose.scale.yml
# builds with WITH_SCALE=true. The default build is unchanged.
ARG WITH_SCALE=false
COPY backend/requirements-scale.txt /app/backend/
RUN if [ "$WITH_SCALE" = "true" ]; then pip install -r /app/backend/requirements-scale.txt; fi

COPY backend /app/backend
COPY frontend /app/frontend

RUN useradd --create-home --uid 10001 app && mkdir -p /data && chown -R app:app /data
USER app
WORKDIR /app/backend

EXPOSE 8000
HEALTHCHECK --interval=15s --timeout=4s --start-period=15s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health', timeout=3)" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
