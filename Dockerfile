FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app \
    MODEL_PATH=/app/models/sentiment.joblib \
    RAG_DOCS_DIR=/app/data/knowledge \
    CHROMA_PATH=/app/chroma \
    ANONYMIZED_TELEMETRY=FALSE

WORKDIR /app

RUN groupadd --system app && useradd --system --gid app --create-home app

COPY requirements-runtime.txt .
RUN pip install --no-cache-dir -r requirements-runtime.txt

COPY api ./api
COPY src ./src
COPY ui ./ui
COPY data/knowledge ./data/knowledge

RUN python src/make_demo.py \
    && python src/train.py \
    && mkdir -p /app/chroma \
    && chown -R app:app /app/models /app/data /app/chroma

USER app

FROM base AS api
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/health', timeout=3)"]
CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]

FROM base AS ui
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
    CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=3)"]
CMD ["streamlit", "run", "ui/app.py", "--server.port=8501", "--server.address=0.0.0.0"]
