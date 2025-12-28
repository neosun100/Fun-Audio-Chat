# Fun-Audio-Chat Docker 一體化版

<p align="center">
  <a href="README.md">English</a> | <a href="README_CN.md">简体中文</a> | <a href="README_TW.md">繁體中文</a> | <a href="README_JP.md">日本語</a>
</p>

<div align="center">

<img src="assets/TONGYI Fun.png" alt="通義百聆" height="80">

**Fun-Audio-Chat** — 大型音訊語言模型，實現自然語音互動

[![Docker](https://img.shields.io/badge/Docker-v0.5.1--allinone-blue?logo=docker)](https://hub.docker.com/r/neosun/fun-audio-chat)
[![License](https://img.shields.io/badge/License-Apache%202.0-green)](LICENSE)
[![arXiv](https://img.shields.io/badge/arXiv-2512.20156-red)](https://arxiv.org/pdf/2512.20156)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Model-yellow)](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

</div>

---

## 🖥️ Web UI 預覽

<div align="center">
<img src="assets/ui-screenshot.png" alt="Fun-Audio-Chat Web UI" width="450">
</div>

---

## ✨ 功能特色

- 🚀 **一體化 Docker 映像檔** — 內嵌模型（約51GB），無需額外下載
- 🎙️ **7種處理模式** — 語音轉文字、語音對話、函數呼叫、ASR、理解、翻譯、摘要
- 🌐 **雙語介面** — 中英文一鍵切換
- ⚙️ **可調參數** — 最大token數、溫度、top_p、重複懲罰
- 📊 **效能指標** — 即時顯示耗時和token統計
- 🔌 **REST API** — 完整API，支援Swagger/ReDoc文件
- 🤖 **MCP支援** — 模型上下文協定，支援AI助手整合

### 內嵌模型

| 模型 | 大小 | 說明 |
|------|------|------|
| Fun-Audio-Chat-8B | ~17GB | 主音訊語言模型（80億參數） |
| Fun-CosyVoice3-0.5B-2512 | ~3GB | 語音合成模型 |

---

## 📋 目錄

- [快速開始](#-快速開始)
- [安裝部署](#-安裝部署)
- [支援模式](#-支援模式)
- [API參考](#-api參考)
- [MCP整合](#-mcp整合)
- [設定說明](#-設定說明)
- [效能指標](#-效能指標)
- [技術棧](#-技術棧)
- [更新日誌](#-更新日誌)
- [貢獻指南](#-貢獻指南)
- [授權條款](#-授權條款)

---

## 🚀 快速開始

### Docker（推薦）

```bash
# 拉取映像檔
docker pull neosun/fun-audio-chat:v0.5.1-allinone

# 使用GPU執行
docker run -d --gpus '"device=0"' -p 18000:8000 --name fun-audio-chat neosun/fun-audio-chat:v0.5.1-allinone

# 存取
# Web介面: http://localhost:18000
# API文件: http://localhost:18000/docs
```

---

## 🔧 安裝部署

### 方式一：Docker Run（最簡單）

```bash
# 指定GPU
docker run -d --gpus '"device=0"' \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone

# 使用所有GPU
docker run -d --gpus all \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone
```

### 方式二：Docker Compose

建立 `docker-compose.yml`：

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

執行：

```bash
docker-compose up -d
```

### 方式三：本機開發

```bash
# 複製儲存庫
git clone --recurse-submodules https://github.com/neosun100/Fun-Audio-Chat
cd Fun-Audio-Chat

# 建立環境
conda create -n FunAudioChat python=3.12 -y
conda activate FunAudioChat

# 安裝相依套件
apt install ffmpeg
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# 下載模型
./download_models.sh

# 執行
python app.py
```

### 驗證

```bash
# 健康檢查
curl http://localhost:18000/health

# GPU狀態
curl http://localhost:18000/api/gpu/status
```

---

## 🎯 支援模式

### 核心模式

| 模式 | 圖示 | 說明 |
|------|------|------|
| **語音轉文字** | 📝 | 將語音轉換為文字，支援AI理解 |
| **語音對話** | 🗣️ | 語音對話，產生語音回覆 |
| **函數呼叫** | ⚡ | 語音觸發函數執行 |

### 擴充模式

| 模式 | 圖示 | 說明 |
|------|------|------|
| **ASR轉錄** | 🎤 | 純音訊轉錄 |
| **音訊理解** | 🧠 | 回答關於音訊內容的問題 |
| **翻譯** | 🌐 | 將音訊翻譯成7種語言 |
| **摘要** | 📋 | 產生簡潔的音訊摘要 |

### 支援的翻譯語言

中文 • English • 日本語 • 한국어 • Français • Deutsch • Español

---

## 📡 API參考

### 端點概覽

| 端點 | 方法 | 說明 |
|------|------|------|
| `/health` | GET | 健康檢查 |
| `/api/gpu/status` | GET | GPU狀態 |
| `/api/gpu/offload` | POST | 釋放GPU記憶體 |
| `/api/s2t` | POST | 語音轉文字 |
| `/api/s2s` | POST | 語音對話 |
| `/api/function_call` | POST | 函數呼叫 |

### 互動式文件

- **Swagger UI**: http://localhost:18000/docs
- **ReDoc**: http://localhost:18000/redoc

### 語音轉文字

```bash
curl -X POST http://localhost:18000/api/s2t \
  -F "audio=@audio.wav" \
  -F "max_tokens=512" \
  -F "instruction=總結這段音訊"
```

### 語音對話

```bash
curl -X POST http://localhost:18000/api/s2s \
  -F "audio=@audio.wav" \
  -F "max_tokens=256" \
  -F "generate_audio=true"
```

### 函數呼叫

```bash
curl -X POST http://localhost:18000/api/function_call \
  -F "audio=@audio.wav" \
  -F 'tools=[{"type":"function","function":{"name":"get_weather","description":"查詢天氣","parameters":{"type":"object","properties":{"city":{"type":"string"}}}}}]'
```

### 回應格式

```json
{
  "text": "產生的回應文字",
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

## 🤖 MCP整合

Fun-Audio-Chat 支援 [模型上下文協定 (MCP)](https://modelcontextprotocol.io/)，可與AI助手整合。

### Claude Desktop 設定

編輯 `~/.config/claude/claude_desktop_config.json`：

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

### 可用MCP工具

| 工具 | 說明 |
|------|------|
| `speech_to_text` | 音訊轉文字 |
| `speech_to_speech` | 語音對話 |
| `function_calling` | 語音觸發函數 |
| `get_gpu_status` | 查詢GPU狀態 |
| `release_gpu_memory` | 釋放GPU記憶體 |

### MCP使用範例

```python
# 語音轉文字
result = speech_to_text(
    audio_path="/path/to/audio.wav",
    instruction="總結這段音訊"
)

# 函數呼叫
tools = [{"type": "function", "function": {"name": "get_weather", ...}}]
result = function_calling(audio_path="/path/to/audio.wav", tools=tools)
```

詳見 [MCP_GUIDE.md](MCP_GUIDE.md)。

---

## ⚙️ 設定說明

### 環境變數

| 變數 | 預設值 | 說明 |
|------|--------|------|
| `CUDA_VISIBLE_DEVICES` | `0` | GPU裝置索引 |
| `GPU_IDLE_TIMEOUT` | `600` | 自動卸載逾時（秒） |
| `MAX_NEW_TOKENS` | `2048` | 最大產生token數 |
| `TEMPERATURE` | `0.8` | 產生溫度 |
| `MODEL_PATH` | `/app/pretrained_models/Fun-Audio-Chat-8B` | 模型路徑 |
| `TTS_MODEL_PATH` | `/app/pretrained_models/Fun-CosyVoice3-0.5B-2512` | TTS模型路徑 |

### 產生參數（UI/API）

| 參數 | 範圍 | 預設值 | 說明 |
|------|------|--------|------|
| `max_tokens` | 64-4096 | 512 | 最大輸出token數 |
| `temperature` | 0-2 | 0.8 | 隨機性控制 |
| `top_p` | 0-1 | 0.9 | 核取樣 |
| `repetition_penalty` | 1-2 | 1.2 | 重複懲罰 |

### GPU需求

- **最低**: 24GB顯存（RTX 3090、RTX 4090）
- **建議**: 40GB+顯存（A100、L40S）

---

## 📊 效能指標

| 音訊長度 | 模式 | Max Tokens | 處理時間 | 速度 |
|----------|------|------------|----------|------|
| 6秒 | S2T | 128 | ~5秒 | 25 tok/s |
| 6秒 | S2T | 512 | ~16秒 | 25 tok/s |
| 6秒 | S2S | 256 | ~25秒 | 25 tok/s |

*測試環境：NVIDIA L40S（48GB顯存）*

### 效能最佳化建議

- 減少 `max_tokens` 可加快回應（512 vs 2048 = 3倍提速）
- 處理時間取決於token數量，而非音訊長度
- 首次請求需載入模型（約6秒），後續請求更快

---

## 🛠️ 技術棧

| 元件 | 技術 |
|------|------|
| 後端 | FastAPI (Python 3.12) |
| 模型 | Fun-Audio-Chat-8B (Transformers) |
| TTS | CosyVoice3-0.5B |
| 前端 | Vanilla JS + CSS |
| 容器 | Docker + NVIDIA Container Toolkit |
| 協定 | REST API + WebSocket + MCP |

---

## 📝 更新日誌

### v0.5.1 (2024-12-28)
- ✅ 完整國際化支援（中/英）
- ✅ UI版本顯示
- ✅ 瀏覽器快取修復

### v0.5.0 (2024-12-28)
- ✅ 擴充模式：ASR、理解、翻譯、摘要
- ✅ 支援7種翻譯語言

### v0.4.0 (2024-12-28)
- ✅ 產生參數面板
- ✅ 系統提示詞編輯器
- ✅ 效能計時顯示

### v0.3.1 (2024-12-28)
- ✅ 一體化Docker映像檔（內嵌模型）
- ✅ GPU隔離修復

---

## 🤝 貢獻指南

歡迎貢獻！請：

1. Fork 本儲存庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'Add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

---

## 📄 授權條款

本專案採用 Apache License 2.0 授權。詳見 [LICENSE](LICENSE)。

基於阿里雲 [Fun-Audio-Chat](https://github.com/FunAudioLLM/Fun-Audio-Chat)。

---

## 🔗 連結

- [原始儲存庫](https://github.com/FunAudioLLM/Fun-Audio-Chat)
- [Docker Hub](https://hub.docker.com/r/neosun/fun-audio-chat)
- [arXiv論文](https://arxiv.org/pdf/2512.20156)
- [HuggingFace模型](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

---

## ⭐ Star 歷史

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Fun-Audio-Chat&type=Date)](https://star-history.com/#neosun100/Fun-Audio-Chat)

## 📱 關注我們

<div align="center">
<img src="https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png" alt="微信公眾號" width="200">
</div>

---

<div align="center">

**版本: v0.5.1-allinone**

Made with ❤️ by Tongyi Fun Team

</div>
