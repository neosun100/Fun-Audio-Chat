# Fun-Audio-Chat All-in-One Docker Image (FastAPI)
FROM nvidia/cuda:12.8.0-cudnn-devel-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install system dependencies + Python 3.12 from deadsnakes PPA
RUN apt-get update && apt-get install -y --no-install-recommends \
    software-properties-common curl wget git build-essential \
    ffmpeg libsndfile1 libsox-dev sox \
    && add-apt-repository -y ppa:deadsnakes/ppa \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
    python3.12 python3.12-venv python3.12-dev \
    && rm -rf /var/lib/apt/lists/* \
    && curl -sS https://bootstrap.pypa.io/get-pip.py | python3.12 \
    && update-alternatives --install /usr/bin/python python /usr/bin/python3.12 1 \
    && update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.12 1

WORKDIR /app

# Copy requirements first for caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128 && \
    pip install --no-cache-dir -r requirements.txt && \
    pip install --no-cache-dir fastmcp sphn aiohttp huggingface_hub

# Copy application code
COPY . .

# Initialize git submodules
RUN git config --global --add safe.directory /app && \
    git submodule update --init --recursive 2>/dev/null || true

# Create directories
RUN mkdir -p /app/pretrained_models /app/saves /app/output /app/logs /app/uploads /app/static

# Copy static files
COPY static/ /app/static/

# Download models (All-in-One)
RUN python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('FunAudioLLM/Fun-Audio-Chat-8B', local_dir='/app/pretrained_models/Fun-Audio-Chat-8B')" && \
    python -c "from huggingface_hub import snapshot_download; \
    snapshot_download('FunAudioLLM/Fun-CosyVoice3-0.5B-2512', local_dir='/app/pretrained_models/Fun-CosyVoice3-0.5B-2512')"

# Environment
ENV PYTHONPATH=/app:/app/third_party/CosyVoice:/app/third_party/CosyVoice/third_party/Matcha-TTS
ENV MODEL_PATH=/app/pretrained_models/Fun-Audio-Chat-8B
ENV TTS_MODEL_PATH=/app/pretrained_models/Fun-CosyVoice3-0.5B-2512
ENV UPLOAD_FOLDER=/app/uploads
ENV OUTPUT_FOLDER=/app/output
ENV STATIC_FOLDER=/app/static

EXPOSE 8000 8001

HEALTHCHECK --interval=30s --timeout=10s --start-period=120s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

CMD ["python", "-m", "uvicorn", "app:app", "--host", "0.0.0.0", "--port", "8000"]
