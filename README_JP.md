# Fun-Audio-Chat Docker オールインワン

<p align="center">
  <a href="README.md">English</a> | <a href="README_CN.md">简体中文</a> | <a href="README_TW.md">繁體中文</a> | <a href="README_JP.md">日本語</a>
</p>

<div align="center">

<img src="assets/TONGYI Fun.png" alt="TONGYI Fun" height="80">

**Fun-Audio-Chat** — 自然な音声インタラクションのための大規模オーディオ言語モデル

[![Docker](https://img.shields.io/badge/Docker-v0.5.1--allinone-blue?logo=docker)](https://hub.docker.com/r/neosun/fun-audio-chat)
[![License](https://img.shields.io/badge/License-Apache%202.0-green)](LICENSE)
[![arXiv](https://img.shields.io/badge/arXiv-2512.20156-red)](https://arxiv.org/pdf/2512.20156)
[![HuggingFace](https://img.shields.io/badge/HuggingFace-Model-yellow)](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

</div>

---

## 🖥️ Web UI プレビュー

<div align="center">
<img src="assets/ui-screenshot.png" alt="Fun-Audio-Chat Web UI" width="450">
</div>

---

## ✨ 機能

- 🚀 **オールインワン Docker イメージ** — モデル内蔵（約51GB）、追加ダウンロード不要
- 🎙️ **7つの処理モード** — S2T、S2S、関数呼び出し、ASR、理解、翻訳、要約
- 🌐 **バイリンガルUI** — 英語と中国語のワンクリック切り替え
- ⚙️ **調整可能なパラメータ** — 最大トークン数、温度、top_p、繰り返しペナルティ
- 📊 **パフォーマンス指標** — リアルタイムの時間とトークン統計
- 🔌 **REST API** — Swagger/ReDocドキュメント付きの完全なAPI
- 🤖 **MCPサポート** — AIアシスタント統合のためのモデルコンテキストプロトコル

### 内蔵モデル

| モデル | サイズ | 説明 |
|--------|--------|------|
| Fun-Audio-Chat-8B | ~17GB | メインオーディオ言語モデル（80億パラメータ） |
| Fun-CosyVoice3-0.5B-2512 | ~3GB | テキスト音声合成 |

---

## 📋 目次

- [クイックスタート](#-クイックスタート)
- [インストール](#-インストール)
- [サポートモード](#-サポートモード)
- [APIリファレンス](#-apiリファレンス)
- [MCP統合](#-mcp統合)
- [設定](#-設定)
- [パフォーマンス](#-パフォーマンス)
- [技術スタック](#-技術スタック)
- [変更履歴](#-変更履歴)
- [貢献](#-貢献)
- [ライセンス](#-ライセンス)

---

## 🚀 クイックスタート

### Docker（推奨）

```bash
# イメージをプル
docker pull neosun/fun-audio-chat:v0.5.1-allinone

# GPUで実行
docker run -d --gpus '"device=0"' -p 18000:8000 --name fun-audio-chat neosun/fun-audio-chat:v0.5.1-allinone

# アクセス
# Web UI: http://localhost:18000
# APIドキュメント: http://localhost:18000/docs
```

---

## 🔧 インストール

### オプション1：Docker Run（最も簡単）

```bash
# 特定のGPUを使用
docker run -d --gpus '"device=0"' \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone

# すべてのGPUを使用
docker run -d --gpus all \
  -p 18000:8000 \
  --name fun-audio-chat \
  neosun/fun-audio-chat:v0.5.1-allinone
```

### オプション2：Docker Compose

`docker-compose.yml`を作成：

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

実行：

```bash
docker-compose up -d
```

### オプション3：ローカル開発

```bash
# リポジトリをクローン
git clone --recurse-submodules https://github.com/neosun100/Fun-Audio-Chat
cd Fun-Audio-Chat

# 環境を作成
conda create -n FunAudioChat python=3.12 -y
conda activate FunAudioChat

# 依存関係をインストール
apt install ffmpeg
pip install torch==2.8.0 torchaudio==2.8.0 --index-url https://download.pytorch.org/whl/cu128
pip install -r requirements.txt

# モデルをダウンロード
./download_models.sh

# 実行
python app.py
```

### 検証

```bash
# ヘルスチェック
curl http://localhost:18000/health

# GPUステータス
curl http://localhost:18000/api/gpu/status
```

---

## 🎯 サポートモード

### コアモード

| モード | アイコン | 説明 |
|--------|----------|------|
| **音声からテキスト** | 📝 | AI理解による音声からテキストへの変換 |
| **音声から音声** | 🗣️ | 音声応答付きの音声会話 |
| **関数呼び出し** | ⚡ | 音声トリガーによる関数実行 |

### 拡張モード

| モード | アイコン | 説明 |
|--------|----------|------|
| **ASR文字起こし** | 🎤 | 純粋なオーディオ文字起こし |
| **オーディオ理解** | 🧠 | オーディオコンテンツに関する質問に回答 |
| **翻訳** | 🌐 | オーディオを7言語に翻訳 |
| **要約** | 📋 | 簡潔なオーディオ要約を生成 |

### サポート言語（翻訳）

中国語 • English • 日本語 • 한국어 • Français • Deutsch • Español

---

## 📡 APIリファレンス

### エンドポイント概要

| エンドポイント | メソッド | 説明 |
|----------------|----------|------|
| `/health` | GET | ヘルスチェック |
| `/api/gpu/status` | GET | GPUステータス |
| `/api/gpu/offload` | POST | GPUメモリを解放 |
| `/api/s2t` | POST | 音声からテキスト |
| `/api/s2s` | POST | 音声から音声 |
| `/api/function_call` | POST | 関数呼び出し |

### インタラクティブドキュメント

- **Swagger UI**: http://localhost:18000/docs
- **ReDoc**: http://localhost:18000/redoc

### 音声からテキスト

```bash
curl -X POST http://localhost:18000/api/s2t \
  -F "audio=@audio.wav" \
  -F "max_tokens=512" \
  -F "instruction=このオーディオを要約してください"
```

### 音声から音声

```bash
curl -X POST http://localhost:18000/api/s2s \
  -F "audio=@audio.wav" \
  -F "max_tokens=256" \
  -F "generate_audio=true"
```

### 関数呼び出し

```bash
curl -X POST http://localhost:18000/api/function_call \
  -F "audio=@audio.wav" \
  -F 'tools=[{"type":"function","function":{"name":"get_weather","description":"天気を取得","parameters":{"type":"object","properties":{"city":{"type":"string"}}}}}]'
```

### レスポンス形式

```json
{
  "text": "生成されたレスポンステキスト",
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

## 🤖 MCP統合

Fun-Audio-Chatは、AIアシスタント統合のための[モデルコンテキストプロトコル（MCP）](https://modelcontextprotocol.io/)をサポートしています。

### Claude Desktop設定

`~/.config/claude/claude_desktop_config.json`を編集：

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

### 利用可能なMCPツール

| ツール | 説明 |
|--------|------|
| `speech_to_text` | オーディオをテキストに変換 |
| `speech_to_speech` | 音声会話 |
| `function_calling` | 音声トリガー関数 |
| `get_gpu_status` | GPUステータスを照会 |
| `release_gpu_memory` | GPUメモリを解放 |

### MCP使用例

```python
# 音声からテキスト
result = speech_to_text(
    audio_path="/path/to/audio.wav",
    instruction="このオーディオを要約してください"
)

# 関数呼び出し
tools = [{"type": "function", "function": {"name": "get_weather", ...}}]
result = function_calling(audio_path="/path/to/audio.wav", tools=tools)
```

詳細は[MCP_GUIDE.md](MCP_GUIDE.md)を参照してください。

---

## ⚙️ 設定

### 環境変数

| 変数 | デフォルト | 説明 |
|------|------------|------|
| `CUDA_VISIBLE_DEVICES` | `0` | GPUデバイスインデックス |
| `GPU_IDLE_TIMEOUT` | `600` | 自動オフロードタイムアウト（秒） |
| `MAX_NEW_TOKENS` | `2048` | 最大生成トークン数 |
| `TEMPERATURE` | `0.8` | 生成温度 |
| `MODEL_PATH` | `/app/pretrained_models/Fun-Audio-Chat-8B` | モデルパス |
| `TTS_MODEL_PATH` | `/app/pretrained_models/Fun-CosyVoice3-0.5B-2512` | TTSモデルパス |

### 生成パラメータ（UI/API）

| パラメータ | 範囲 | デフォルト | 説明 |
|------------|------|------------|------|
| `max_tokens` | 64-4096 | 512 | 最大出力トークン数 |
| `temperature` | 0-2 | 0.8 | ランダム性制御 |
| `top_p` | 0-1 | 0.9 | 核サンプリング |
| `repetition_penalty` | 1-2 | 1.2 | 繰り返しペナルティ |

### GPU要件

- **最小**: 24GB VRAM（RTX 3090、RTX 4090）
- **推奨**: 40GB+ VRAM（A100、L40S）

---

## 📊 パフォーマンス

| オーディオ長 | モード | Max Tokens | 処理時間 | 速度 |
|--------------|--------|------------|----------|------|
| 6秒 | S2T | 128 | ~5秒 | 25 tok/s |
| 6秒 | S2T | 512 | ~16秒 | 25 tok/s |
| 6秒 | S2S | 256 | ~25秒 | 25 tok/s |

*NVIDIA L40S（48GB VRAM）でテスト*

### パフォーマンスのヒント

- より速いレスポンスのために`max_tokens`を減らす（512 vs 2048 = 3倍高速化）
- 処理時間はオーディオ長ではなくトークン数に依存
- 最初のリクエストはモデルをロード（約6秒）、以降のリクエストは高速

---

## 🛠️ 技術スタック

| コンポーネント | 技術 |
|----------------|------|
| バックエンド | FastAPI (Python 3.12) |
| モデル | Fun-Audio-Chat-8B (Transformers) |
| TTS | CosyVoice3-0.5B |
| フロントエンド | Vanilla JS + CSS |
| コンテナ | Docker + NVIDIA Container Toolkit |
| プロトコル | REST API + WebSocket + MCP |

---

## 📝 変更履歴

### v0.5.1 (2024-12-28)
- ✅ 完全なi18nサポート（EN/CN）
- ✅ UIバージョン表示
- ✅ no-cacheヘッダーによるブラウザキャッシュ修正

### v0.5.0 (2024-12-28)
- ✅ 拡張モード：ASR、理解、翻訳、要約
- ✅ 7翻訳言語サポート

### v0.4.0 (2024-12-28)
- ✅ 生成パラメータパネル
- ✅ システムプロンプトエディタ
- ✅ パフォーマンスタイミング表示

### v0.3.1 (2024-12-28)
- ✅ 内蔵モデル付きオールインワンDockerイメージ
- ✅ GPU分離修正（device_ids）

---

## 🤝 貢献

貢献を歓迎します！以下の手順で：

1. リポジトリをフォーク
2. 機能ブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'Add amazing feature'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. プルリクエストを開く

---

## 📄 ライセンス

このプロジェクトはApache License 2.0の下でライセンスされています。詳細は[LICENSE](LICENSE)を参照してください。

Alibaba Cloudの[Fun-Audio-Chat](https://github.com/FunAudioLLM/Fun-Audio-Chat)に基づいています。

---

## 🔗 リンク

- [オリジナルリポジトリ](https://github.com/FunAudioLLM/Fun-Audio-Chat)
- [Docker Hub](https://hub.docker.com/r/neosun/fun-audio-chat)
- [arXiv論文](https://arxiv.org/pdf/2512.20156)
- [HuggingFaceモデル](https://huggingface.co/FunAudioLLM/Fun-Audio-Chat-8B)

---

## ⭐ Star履歴

[![Star History Chart](https://api.star-history.com/svg?repos=neosun100/Fun-Audio-Chat&type=Date)](https://star-history.com/#neosun100/Fun-Audio-Chat)

## 📱 フォローする

<div align="center">
<img src="https://img.aws.xin/uPic/扫码_搜索联合传播样式-标准色版.png" alt="WeChat" width="200">
</div>

---

<div align="center">

**バージョン: v0.5.1-allinone**

Made with ❤️ by Tongyi Fun Team

</div>
