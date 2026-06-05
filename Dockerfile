FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY proto ./proto
COPY scripts ./scripts
COPY src ./src
ENV PYTHONPATH=/app/src
EXPOSE 50051
CMD ["python", "-m", "dvdb.server", "--host", "0.0.0.0", "--port", "50051"]
