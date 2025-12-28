# Fun-Audio-Chat Docker All-in-One

<p align="center">
  <a href="README.md">English</a> | <a href="README_CN.md">简体中文</a> | <a href="README_TW.md">繁體中文</a> | <a href="README_JP.md">日本語</a>
</p>

<div align="center">

<img src="assets/TONGYI Fun.png" alt="TONGYI Fun" height="80">

**Fun-Audio-Chat** — Large Audio Language Model for Natural Voice Interactions

[![Docker](https://img.shields.io/badge/Docker-v0.5.1--allinone-blue?logo=docker)](https://hub.docker.com/r/neosun/fun-audio-chat)
[![License](https://img.shields.io/badge/License-Apache%202.0-green)](LICENSE)
[![arXiv](https://img.shields.io/badge/arXiv-2512.20156-red)](https://arxiv.org/pdf/2512.20156)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Model-yellow)](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

</div>

---

## 🖥️ Web UI Preview

<div align="center">
<img src="assets/ui-screenshot.png" alt="Fun-Audio-Chat Web UI" width="450">
</div>

---

## ✨ Features

- 🚀 **All-in-One Docker Image** — Models embedded (~51GB), no additional downloads
- 🎙️ **7 Processing Modes** — S2T, S2S, Function Calling, ASR, Understanding, Translate, Summarize
- 🌐 **Bilingual UI** — English and Chinese interface with one-click switch
- ⚙️ **Adjustable Parameters** — Max tokens, temperature, top_p, repetition penalty
- 📊 **Performance Metrics** — Real-time timing and token statistics
- 🔌 **REST API** — Full API with Swagger/ReDoc documentation
- 🤖 **MCP Support** — Model Context Protocol for AI assistant integration

### Embedded Models

| Model | Size | Description |
|-------|------|-------------|
| Fun-Audio-Chat-8B | ~17GB | Main audio language model (8B parameters) |
| Fun-CosyVoice3-0.5B-2512 | ~3GB | Text-to-speech synthesis |

---

## 📋 Table of Contents

- [Quick Start](#-quick-start)
- [Installation](#-installation)
- [Supported Modes](#-supported-modes)
- [API Reference](#-api-reference)
- [MCP Integration](#-mcp-integration)
- [Configuration](#-configuration)
- [Performance](#-performance)
- [Tech Stack](#-tech-stack)
- [Changelog](#-changelog)
- [Contributing](#-contributing)
- [License](#-license)

---

## 🚀 Quick Start

### Docker (Recommended)

```bash
# Pull image
docker pull neosun/fun-audio-chat:v0.5.1-allinone

# Run with GPU
docker run -d --gpus '"device=0"' -p 18000:8000 --name fun-audio-chat neosun/fun-audio-chat:v0.5.1-allinone

# Access
# Web UI: http://localhost:18000
# API Docs: http://localhost:18000/docs
```

---

## 🔧 Installation

### Option 1: Docker Run (Simplest)

```bash
# Using specific GPU
docker run -d --gpus '"device=0"' \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone

# Using all GPUs
docker run -d --gpus all \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone
```

### Option 2: Docker Compose

Create `docker-compose.yml`:

```yaml
services:
  fun-audio-chat:
    image: neosun/fun-audio-chat:v0.5.1-allinone
    container_name: fun-audio-chat
    restart: unless-stopped
    ports:
      - "18000:8000"
    environment:
      - CUDA_VISIBLE_DEVICES=0
      - GPU_IDLE_TIMEOUT=600
    volumes:
      - ./output:/app/output
      - ./logs:/app/logs
    deploy:
      resources:
        reservations:
          devices:
            - driver: nvidia
              device_ids: ["0"]
              capabilities: [gpu]
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 120s
```

Run:

```bash
docker-compose up -d
```

### Option 3: Local Development

```bash
# Clone repository
git clone --recurse-submodules https://github.com/neosun100/Fun-Audio-Chat
cd Fun-Audio-Chat

# Create environment
conda create -n FunAudioChat python=3.12 -y
conda activate FunAudioChat

# Install dependencies
apt install ffmpeg
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# Download models
./download_models.sh

# Run
python app.py
```

### Verification

```bash
# Health check
curl http://localhost:18000/health

# GPU status
curl http://localhost:18000/api/gpu/status
```

---

## 🎯 Supported Modes

### Core Modes

| Mode | Icon | Description |
|------|------|-------------|
| **Speech to Text** | 📝 | Convert speech to text with AI understanding |
| **Speech to Speech** | 🗣️ | Voice conversation with audio response |
| **Function Calling** | ⚡ | Voice-triggered function execution |

### Extended Modes

| Mode | Icon | Description |
|------|------|-------------|
| **ASR Transcribe** | 🎤 | Pure audio transcription |
| **Audio Understanding** | 🧠 | Answer questions about audio content |
| **Translate** | 🌐 | Translate audio to 7 languages |
| **Summarize** | 📋 | Generate concise audio summary |

### Supported Languages (Translation)

Chinese (中文) • English • Japanese (日本語) • Korean (한국어) • French (Français) • German (Deutsch) • Spanish (Español)

---

## 📡 API Reference

### Endpoints Overview

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check |
| `/api/gpu/status` | GET | GPU status |
| `/api/gpu/offload` | POST | Release GPU memory |
| `/api/s2t` | POST | Speech to Text |
| `/api/s2s` | POST | Speech to Speech |
| `/api/function_call` | POST | Function Calling |

### Interactive Documentation

- **Swagger UI**: http://localhost:18000/docs
- **ReDoc**: http://localhost:18000/redoc

### Speech to Text

```bash
curl -X POST http://localhost:18000/api/s2t \
  -F "audio=@audio.wav" \
  -F "max_tokens=512" \
  -F "instruction=Summarize this audio"
```

### Speech to Speech

```bash
curl -X POST http://localhost:18000/api/s2s \
  -F "audio=@audio.wav" \
  -F "max_tokens=256" \
  -F "generate_audio=true"
```

### Function Calling

```bash
curl -X POST http://localhost:18000/api/function_call \
  -F "audio=@audio.wav" \
  -F 'tools=[{"type":"function","function":{"name":"get_weather","description":"Get weather","parameters":{"type":"object","properties":{"city":{"type":"string"}}}}}]'
```

### Response Format

```json
{
  "text": "Generated response text",
  "mode": "s2t",
  "status": "success",
  "timings": {
    "audio_duration": 6.0,
    "preprocess": 0.07,
    "generate": 10.5,
    "total": 16.8,
    "input_tokens": 53,
    "output_tokens": 256
  }
}
```

---

## 🤖 MCP Integration

Fun-Audio-Chat supports [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) for AI assistant integration.

### Claude Desktop Configuration

Edit `~/.config/claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "fun-audio-chat": {
      "command": "docker",
      "args": ["exec", "-i", "fun-audio-chat", "python", "mcp_server.py"]
    }
  }
}
```

### Available MCP Tools

| Tool | Description |
|------|-------------|
| `speech_to_text` | Convert audio to text |
| `speech_to_speech` | Voice conversation |
| `function_calling` | Voice-triggered functions |
| `get_gpu_status` | Query GPU status |
| `release_gpu_memory` | Free GPU memory |

### MCP Usage Example

```python
# Speech to Text
result = speech_to_text(
    audio_path="/path/to/audio.wav",
    instruction="Summarize this audio"
)

# Function Calling
tools = [{"type": "function", "function": {"name": "get_weather", ...}}]
result = function_calling(audio_path="/path/to/audio.wav", tools=tools)
```

See [MCP_GUIDE.md](MCP_GUIDE.md) for detailed documentation.

---

## ⚙️ Configuration

### Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `CUDA_VISIBLE_DEVICES` | `0` | GPU device index |
| `GPU_IDLE_TIMEOUT` | `600` | Auto-offload timeout (seconds) |
| `MAX_NEW_TOKENS` | `2048` | Maximum generation tokens |
| `TEMPERATURE` | `0.8` | Generation temperature |
| `MODEL_PATH` | `/app/pretrained_models/Fun-Audio-Chat-8B` | Model path |
| `TTS_MODEL_PATH` | `/app/pretrained_models/Fun-CosyVoice3-0.5B-2512` | TTS model path |

### Generation Parameters (UI/API)

| Parameter | Range | Default | Description |
|-----------|-------|---------|-------------|
| `max_tokens` | 64-4096 | 512 | Maximum output tokens |
| `temperature` | 0-2 | 0.8 | Randomness control |
| `top_p` | 0-1 | 0.9 | Nucleus sampling |
| `repetition_penalty` | 1-2 | 1.2 | Repetition penalty |

### GPU Requirements

- **Minimum**: 24GB VRAM (RTX 3090, RTX 4090)
- **Recommended**: 40GB+ VRAM (A100, L40S)

---

## 📊 Performance

| Audio Length | Mode | Max Tokens | Processing Time | Speed |
|--------------|------|------------|-----------------|-------|
| 6s | S2T | 128 | ~5s | 25 tok/s |
| 6s | S2T | 512 | ~16s | 25 tok/s |
| 6s | S2S | 256 | ~25s | 25 tok/s |

*Tested on NVIDIA L40S (48GB VRAM)*

### Performance Tips

- Reduce `max_tokens` for faster responses (512 vs 2048 = 3x speedup)
- Processing time is token-count dependent, not audio-length dependent
- First request loads model (~6s), subsequent requests are faster

---

## 🛠️ Tech Stack

| Component | Technology |
|-----------|------------|
| Backend | FastAPI (Python 3.12) |
| Model | Fun-Audio-Chat-8B (Transformers) |
| TTS | CosyVoice3-0.5B |
| Frontend | Vanilla JS + CSS |
| Container | Docker + NVIDIA Container Toolkit |
| Protocol | REST API + WebSocket + MCP |

---

## 📝 Changelog

### v0.5.1 (2024-12-28)
- ✅ Complete i18n support (EN/CN)
- ✅ Version display in UI
- ✅ Browser cache fix with no-cache headers

### v0.5.0 (2024-12-28)
- ✅ Extended modes: ASR, Understanding, Translate, Summarize
- ✅ 7 translation languages support

### v0.4.0 (2024-12-28)
- ✅ Generation parameters panel
- ✅ System prompt editor
- ✅ Performance timing display

### v0.3.1 (2024-12-28)
- ✅ All-in-One Docker image with embedded models
- ✅ GPU isolation fix (device_ids)

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the Apache License 2.0. See [LICENSE](LICENSE) for details.

Based on [Fun-Audio-Chat](https://github.com/FunAudioLLM/Fun-Audio-Chat) by Alibaba Cloud.

---

## 🔗 Links

- [Original Repository](https://github.com/FunAudioLLM/Fun-Audio-Chat)
- [Docker Hub](https://hub.docker.com/r/neosun/fun-audio-chat)
- [arXiv Paper](https://arxiv.org/pdf/2512.20156)
- [HuggingFace Model](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

---

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Fun-Audio-Chat&type=Date)](https://star-history.com/#neosun100/Fun-Audio-Chat)

## 📱 Follow Us

<div align="center">
<img src="https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png" alt="WeChat" width="200">
</div>

---

<div align="center">

**Version: v0.5.1-allinone**

Made with ❤️ by Tongyi Fun Team

</div>
