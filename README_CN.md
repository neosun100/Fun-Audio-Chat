# Fun-Audio-Chat Docker 一体化版

<p align="center">
  <a href="README.md">English</a> | <a href="README_CN.md">简体中文</a> | <a href="README_TW.md">繁體中文</a> | <a href="README_JP.md">日本語</a>
</p>

<div align="center">

<img src="assets/TONGYI Fun.png" alt="通义百聆" height="80">

**Fun-Audio-Chat** — 大型音频语言模型，实现自然语音交互

[![Docker](https://img.shields.io/badge/Docker-v0.5.1--allinone-blue?logo=docker)](https://hub.docker.com/r/neosun/fun-audio-chat)
[![License](https://img.shields.io/badge/License-Apache%202.0-green)](LICENSE)
[![arXiv](https://img.shields.io/badge/arXiv-2512.20156-red)](https://arxiv.org/pdf/2512.20156)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Model-yellow)](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

</div>

---

## 🖥️ Web UI 预览

<div align="center">
<img src="assets/ui-screenshot.png" alt="Fun-Audio-Chat Web UI" width="450">
</div>

---

## ✨ 功能特性

- 🚀 **一体化 Docker 镜像** — 内嵌模型（约51GB），无需额外下载
- 🎙️ **7种处理模式** — 语音转文本、语音对话、函数调用、ASR、理解、翻译、摘要
- 🌐 **双语界面** — 中英文一键切换
- ⚙️ **可调参数** — 最大token数、温度、top_p、重复惩罚
- 📊 **性能指标** — 实时显示耗时和token统计
- 🔌 **REST API** — 完整API，支持Swagger/ReDoc文档
- 🤖 **MCP支持** — 模型上下文协议，支持AI助手集成

### 内嵌模型

| 模型 | 大小 | 说明 |
|------|------|------|
| Fun-Audio-Chat-8B | ~17GB | 主音频语言模型（80亿参数） |
| Fun-CosyVoice3-0.5B-2512 | ~3GB | 语音合成模型 |

---

## 📋 目录

- [快速开始](#-快速开始)
- [安装部署](#-安装部署)
- [支持模式](#-支持模式)
- [API参考](#-api参考)
- [MCP集成](#-mcp集成)
- [配置说明](#-配置说明)
- [性能指标](#-性能指标)
- [技术栈](#-技术栈)
- [更新日志](#-更新日志)
- [贡献指南](#-贡献指南)
- [许可证](#-许可证)

---

## 🚀 快速开始

### Docker（推荐）

```bash
# 拉取镜像
docker pull neosun/fun-audio-chat:v0.5.1-allinone

# 使用GPU运行
docker run -d --gpus '"device=0"' -p 18000:8000 --name fun-audio-chat neosun/fun-audio-chat:v0.5.1-allinone

# 访问
# Web界面: http://localhost:18000
# API文档: http://localhost:18000/docs
```

---

## 🔧 安装部署

### 方式一：Docker Run（最简单）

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

创建 `docker-compose.yml`：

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

运行：

```bash
docker-compose up -d
```

### 方式三：本地开发

```bash
# 克隆仓库
git clone --recurse-submodules https://github.com/neosun100/Fun-Audio-Chat
cd Fun-Audio-Chat

# 创建环境
conda create -n FunAudioChat python=3.12 -y
conda activate FunAudioChat

# 安装依赖
apt install ffmpeg
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# 下载模型
./download_models.sh

# 运行
python app.py
```

### 验证

```bash
# 健康检查
curl http://localhost:18000/health

# GPU状态
curl http://localhost:18000/api/gpu/status
```

---

## 🎯 支持模式

### 核心模式

| 模式 | 图标 | 说明 |
|------|------|------|
| **语音转文本** | 📝 | 将语音转换为文本，支持AI理解 |
| **语音对话** | 🗣️ | 语音对话，生成语音回复 |
| **函数调用** | ⚡ | 语音触发函数执行 |

### 扩展模式

| 模式 | 图标 | 说明 |
|------|------|------|
| **ASR转录** | 🎤 | 纯音频转录 |
| **音频理解** | 🧠 | 回答关于音频内容的问题 |
| **翻译** | 🌐 | 将音频翻译成7种语言 |
| **摘要** | 📋 | 生成简洁的音频摘要 |

### 支持的翻译语言

中文 • English • 日本語 • 한국어 • Français • Deutsch • Español

---

## 📡 API参考

### 接口概览

| 接口 | 方法 | 说明 |
|------|------|------|
| `/health` | GET | 健康检查 |
| `/api/gpu/status` | GET | GPU状态 |
| `/api/gpu/offload` | POST | 释放GPU显存 |
| `/api/s2t` | POST | 语音转文本 |
| `/api/s2s` | POST | 语音对话 |
| `/api/function_call` | POST | 函数调用 |

### 交互式文档

- **Swagger UI**: http://localhost:18000/docs
- **ReDoc**: http://localhost:18000/redoc

### 语音转文本

```bash
curl -X POST http://localhost:18000/api/s2t \
  -F "audio=@audio.wav" \
  -F "max_tokens=512" \
  -F "instruction=总结这段音频"
```

### 语音对话

```bash
curl -X POST http://localhost:18000/api/s2s \
  -F "audio=@audio.wav" \
  -F "max_tokens=256" \
  -F "generate_audio=true"
```

### 函数调用

```bash
curl -X POST http://localhost:18000/api/function_call \
  -F "audio=@audio.wav" \
  -F 'tools=[{"type":"function","function":{"name":"get_weather","description":"查询天气","parameters":{"type":"object","properties":{"city":{"type":"string"}}}}}]'
```

### 响应格式

```json
{
  "text": "生成的响应文本",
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

## 🤖 MCP集成

Fun-Audio-Chat 支持 [模型上下文协议 (MCP)](https://modelcontextprotocol.io/)，可与AI助手集成。

### Claude Desktop 配置

编辑 `~/.config/claude/claude_desktop_config.json`：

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

| 工具 | 说明 |
|------|------|
| `speech_to_text` | 音频转文本 |
| `speech_to_speech` | 语音对话 |
| `function_calling` | 语音触发函数 |
| `get_gpu_status` | 查询GPU状态 |
| `release_gpu_memory` | 释放GPU显存 |

### MCP使用示例

```python
# 语音转文本
result = speech_to_text(
    audio_path="/path/to/audio.wav",
    instruction="总结这段音频"
)

# 函数调用
tools = [{"type": "function", "function": {"name": "get_weather", ...}}]
result = function_calling(audio_path="/path/to/audio.wav", tools=tools)
```

详见 [MCP_GUIDE.md](MCP_GUIDE.md)。

---

## ⚙️ 配置说明

### 环境变量

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `CUDA_VISIBLE_DEVICES` | `0` | GPU设备索引 |
| `GPU_IDLE_TIMEOUT` | `600` | 自动卸载超时（秒） |
| `MAX_NEW_TOKENS` | `2048` | 最大生成token数 |
| `TEMPERATURE` | `0.8` | 生成温度 |
| `MODEL_PATH` | `/app/pretrained_models/Fun-Audio-Chat-8B` | 模型路径 |
| `TTS_MODEL_PATH` | `/app/pretrained_models/Fun-CosyVoice3-0.5B-2512` | TTS模型路径 |

### 生成参数（UI/API）

| 参数 | 范围 | 默认值 | 说明 |
|------|------|--------|------|
| `max_tokens` | 64-4096 | 512 | 最大输出token数 |
| `temperature` | 0-2 | 0.8 | 随机性控制 |
| `top_p` | 0-1 | 0.9 | 核采样 |
| `repetition_penalty` | 1-2 | 1.2 | 重复惩罚 |

### GPU要求

- **最低**: 24GB显存（RTX 3090、RTX 4090）
- **推荐**: 40GB+显存（A100、L40S）

---

## 📊 性能指标

| 音频长度 | 模式 | Max Tokens | 处理时间 | 速度 |
|----------|------|------------|----------|------|
| 6秒 | S2T | 128 | ~5秒 | 25 tok/s |
| 6秒 | S2T | 512 | ~16秒 | 25 tok/s |
| 6秒 | S2S | 256 | ~25秒 | 25 tok/s |

*测试环境：NVIDIA L40S（48GB显存）*

### 性能优化建议

- 减少 `max_tokens` 可加快响应（512 vs 2048 = 3倍提速）
- 处理时间取决于token数量，而非音频长度
- 首次请求需加载模型（约6秒），后续请求更快

---

## 🛠️ 技术栈

| 组件 | 技术 |
|------|------|
| 后端 | FastAPI (Python 3.12) |
| 模型 | Fun-Audio-Chat-8B (Transformers) |
| TTS | CosyVoice3-0.5B |
| 前端 | Vanilla JS + CSS |
| 容器 | Docker + NVIDIA Container Toolkit |
| 协议 | REST API + WebSocket + MCP |

---

## 📝 更新日志

### v0.5.1 (2024-12-28)
- ✅ 完整国际化支持（中/英）
- ✅ UI版本显示
- ✅ 浏览器缓存修复

### v0.5.0 (2024-12-28)
- ✅ 扩展模式：ASR、理解、翻译、摘要
- ✅ 支持7种翻译语言

### v0.4.0 (2024-12-28)
- ✅ 生成参数面板
- ✅ 系统提示词编辑器
- ✅ 性能计时显示

### v0.3.1 (2024-12-28)
- ✅ 一体化Docker镜像（内嵌模型）
- ✅ GPU隔离修复

---

## 🤝 贡献指南

欢迎贡献！请：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送分支 (`git push origin feature/amazing-feature`)
5. 提交 Pull Request

---

## 📄 许可证

本项目采用 Apache License 2.0 许可证。详见 [LICENSE](LICENSE)。

基于阿里云 [Fun-Audio-Chat](https://github.com/FunAudioLLM/Fun-Audio-Chat)。

---

## 🔗 链接

- [原始仓库](https://github.com/FunAudioLLM/Fun-Audio-Chat)
- [Docker Hub](https://hub.docker.com/r/neosun/fun-audio-chat)
- [arXiv论文](https://arxiv.org/pdf/2512.20156)
- [HuggingFace模型](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

---

## ⭐ Star 历史

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Fun-Audio-Chat&type=Date)](https://star-history.com/#neosun100/Fun-Audio-Chat)

## 📱 关注我们

<div align="center">
<img src="https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png" alt="微信公众号" width="200">
</div>

---

<div align="center">

**版本: v0.5.1-allinone**

Made with ❤️ by Tongyi Fun Team

</div>
