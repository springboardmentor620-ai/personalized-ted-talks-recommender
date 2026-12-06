FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 HF_HOME=/cache/huggingface TED_DATABASE_PATH=/data/ted_agent.db
COPY requirements.txt .
RUN python -m pip install --no-cache-dir --timeout 120 --retries 8 pip==26.2.1
RUN pip install --no-cache-dir --timeout 120 --retries 8 torch==2.15.0 --index-url https://download.pytorch.org/whl/cpu
RUN pip install --no-cache-dir --timeout 120 --retries 8 -r requirements.txt
RUN python -m pip install --no-cache-dir --timeout 120 --retries 8 pyarrow==26.0.1
COPY backend/ backend/
COPY hybrid_v2_model.pkl ted_main_v2.csv ted_talks_categorized.csv ./
RUN mkdir -p /data /cache
WORKDIR /app/backend
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000}"]