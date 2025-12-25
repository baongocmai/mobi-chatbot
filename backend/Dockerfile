FROM python:3.10-slim AS base

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy requirements
COPY requirements_global.txt /app/requirements.txt

# Install Python packages with optimizations
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt --timeout 1000 --retries 5

FROM python:3.10-slim AS production

WORKDIR /app

RUN apt-get update && apt-get install -y curl && rm -rf /var/lib/apt/lists/*

COPY --from=base /usr/local/lib/python3.10/site-packages /usr/local/lib/python3.10/site-packages
COPY --from=base /usr/local/bin /usr/local/bin

COPY backend/ /app/

RUN mkdir -p /app/data

RUN useradd --create-home --shell /bin/bash app && \
    chown -R app:app /app
USER app

# Expose API port
EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=15s --start-period=30s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["sh", "-c", "gunicorn -k uvicorn.workers.UvicornWorker --workers ${API_WORKERS:-4} --worker-connections 1000 --max-requests 10000 --max-requests-jitter 1000 --timeout ${REQUEST_TIMEOUT:-30} --bind 0.0.0.0:${API_PORT:-8000} --access-logfile - --error-logfile - app_production_optimized:app"]
