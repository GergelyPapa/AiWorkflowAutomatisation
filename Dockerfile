FROM python:3.10-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy orchestrator requirements
COPY orchestrator.py .
COPY chatbot/requirements.txt chatbot/
COPY workflow/requirements.txt workflow/
COPY content/requirements.txt content/
COPY documents/requirements.txt documents/

# Install Python dependencies
RUN pip install --no-cache-dir -r chatbot/requirements.txt && \
    pip install --no-cache-dir -r workflow/requirements.txt && \
    pip install --no-cache-dir -r content/requirements.txt && \
    pip install --no-cache-dir -r documents/requirements.txt && \
    pip install httpx uvicorn fastapi

# Copy all source files
COPY . .

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:9000/status || exit 1

# Run orchestrator
ENV PORT=9000
CMD ["python", "-u", "orchestrator.py"]
