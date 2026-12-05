# Use Python 3.12 slim image
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y \
    ca-certificates \
    gcc \
    postgresql-client \
    && rm -rf /var/lib/apt/lists/*

# Manifests first so dependency installs stay cached when only source changes.
COPY pyproject.toml uv.lock ./
COPY apps/api/pyproject.toml apps/api/pyproject.toml
COPY apps/persistence-worker/pyproject.toml apps/persistence-worker/pyproject.toml
COPY apps/anomaly-detector/pyproject.toml apps/anomaly-detector/pyproject.toml
COPY src/packages/core/pyproject.toml src/packages/core/pyproject.toml
COPY src/packages/streaming/pyproject.toml src/packages/streaming/pyproject.toml
COPY src/packages/identity/pyproject.toml src/packages/identity/pyproject.toml
COPY src/packages/documents/pyproject.toml src/packages/documents/pyproject.toml
COPY src/packages/alerts/pyproject.toml src/packages/alerts/pyproject.toml
COPY src/packages/aircraft/pyproject.toml src/packages/aircraft/pyproject.toml
COPY src/packages/aircraft_telemetry/pyproject.toml src/packages/aircraft_telemetry/pyproject.toml
COPY src/packages/weather/pyproject.toml src/packages/weather/pyproject.toml
COPY src/packages/anomalies/pyproject.toml src/packages/anomalies/pyproject.toml

RUN uv sync --frozen --package trakr-api --no-dev --no-install-project --no-install-workspace

COPY apps/api apps/api
COPY apps/persistence-worker apps/persistence-worker
COPY src/packages src/packages

RUN uv sync --frozen --no-dev --package trakr-api --package trakr-persistence-worker

EXPOSE 8000

CMD ["uvicorn", "trakr_api.main:app", "--host", "0.0.0.0", "--port", "8000"]
