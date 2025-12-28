#!/bin/bash
# Fun-Audio-Chat 模型下载脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   Fun-Audio-Chat 模型下载${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

mkdir -p pretrained_models

# 检查是否安装了 huggingface-cli
if ! command -v huggingface-cli &> /dev/null; then
    echo -e "${YELLOW}安装 huggingface-cli...${NC}"
    pip install -U huggingface_hub
fi

echo ""
echo "开始下载模型 (约 16GB)..."
echo ""

# 下载主模型
echo -e "${GREEN}[1/2] 下载 Fun-Audio-Chat-8B...${NC}"
huggingface-cli download FunAudioLLM/Fun-Audio-Chat-8B \
    --local-dir ./pretrained_models/Fun-Audio-Chat-8B \
    --resume-download

# 下载 TTS 模型
echo -e "${GREEN}[2/2] 下载 Fun-CosyVoice3-0.5B-2512...${NC}"
huggingface-cli download FunAudioLLM/Fun-CosyVoice3-0.5B-2512 \
    --local-dir ./pretrained_models/Fun-CosyVoice3-0.5B-2512 \
    --resume-download

echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}   模型下载完成!${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo "现在可以运行: ./start.sh"
