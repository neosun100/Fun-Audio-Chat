# Fun-Audio-Chat Docker Image
FROM nvidia/cuda:12.8.0-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.12 python3.12-venv python3.12-dev python3-pip \
    ffmpeg git curl wget build-essential \
    libsndfile1 libsox-dev sox \
    && rm -rf /var/lib/apt/lists/* \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.12 1 \
    && update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.12 1

# Set working directory
WORKDIR /app

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir flask flask-cors flasgger gunicorn fastmcp sphn aiohttp

# Copy application code
COPY . .

# Initialize git submodules if needed
RUN git config --global --add safe.directory /app && \
    git submodule update --init --recursive 2>/dev/null || true

# Create necessary directories
RUN mkdir -p /app/pretrained_models /app/saves /app/output /app/logs

# Set PYTHONPATH
ENV PYTHONPATH=/app:/app/third_party/CosyVoice:/app/third_party/CosyVoice/third_party/Matcha-TTS

# Expose ports: 8000 for API/UI, 8001 for MCP
EXPOSE 8000 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Default command
CMD ["python", "app.py"]
