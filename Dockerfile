FROM python:3.11-slim AS builder

ENV PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PATH="/opt/venv/bin:$PATH"

RUN python -m venv /opt/venv
WORKDIR /build

COPY requirements-runtime.txt .
RUN pip install --retries 5 --timeout 180 -r requirements-runtime.txt

# The builder is also used by the one-shot model-init service in Compose.
COPY src ./src

FROM python:3.11-slim AS api

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    PATH="/opt/venv/bin:$PATH" \
    MODEL_PATH=/models/sentiment.joblib \
    RAG_DOCS_DIR=/app/data/knowledge \
    CHROMA_PATH=/app/chroma \
    ANONYMIZED_TELEMETRY=FALSE

RUN groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 --gid appuser --create-home appuser
WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY api ./api
COPY src ./src
COPY data/knowledge ./data/knowledge
RUN mkdir -p /app/chroma && chown -R appuser:appuser /app

USER appuser
EXPOSE 8000
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=2)"]
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]

FROM python:3.11-slim AS ui

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/opt/venv/bin:$PATH"

RUN groupadd --system --gid 10001 appuser \
    && useradd --system --uid 10001 --gid appuser --create-home appuser
WORKDIR /app

COPY --from=builder /opt/venv /opt/venv
COPY ui ./ui
RUN chown -R appuser:appuser /app

USER appuser
EXPOSE 8501
HEALTHCHECK --interval=10s --timeout=3s --start-period=10s --retries=5 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=2)"]
CMD ["streamlit", "run", "ui/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
