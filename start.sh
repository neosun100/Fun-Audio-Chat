#!/bin/bash
# Fun-Audio-Chat 一键启动脚本

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查 nvidia-docker
check_nvidia_docker() {
    log_info "检查 nvidia-docker 环境..."
    if ! command -v nvidia-smi &> /dev/null; then
        log_error "nvidia-smi 未找到，请确保已安装 NVIDIA 驱动"
        exit 1
    fi
    if ! docker info 2>/dev/null | grep -q "Runtimes.*nvidia"; then
        log_warn "nvidia-docker runtime 可能未配置，尝试继续..."
    fi
    log_info "nvidia-docker 环境检查通过"
}

# 自动选择显存占用最少的 GPU
select_gpu() {
    log_info "检测可用 GPU..."
    GPU_INFO=$(nvidia-smi --query-gpu=index,memory.used,memory.total,name --format=csv,noheader,nounits)
    echo "$GPU_INFO" | while IFS=',' read -r idx used total name; do
        free=$((total - used))
        echo -e "  GPU $idx: ${name} - 已用: ${used}MiB / 总计: ${total}MiB (空闲: ${free}MiB)"
    done
    
    # 选择显存占用最少的 GPU
    GPU_ID=$(nvidia-smi --query-gpu=index,memory.used --format=csv,noheader,nounits | \
             sort -t',' -k2 -n | head -1 | cut -d',' -f1 | tr -d ' ')
    
    log_info "自动选择 GPU $GPU_ID (显存占用最少)"
    export NVIDIA_VISIBLE_DEVICES=$GPU_ID
    export CUDA_VISIBLE_DEVICES=$GPU_ID
    export TTS_GPU=0  # 容器内使用 GPU 0
}

# 检查端口占用
check_port() {
    local port=$1
    if ss -tlnp 2>/dev/null | grep -q ":${port} "; then
        return 1
    fi
    return 0
}

# 查找可用端口
find_available_port() {
    local start_port=$1
    local port=$start_port
    while ! check_port $port; do
        log_warn "端口 $port 已被占用，尝试下一个..."
        port=$((port + 1))
        if [ $port -gt $((start_port + 100)) ]; then
            log_error "无法找到可用端口 (尝试范围: $start_port - $port)"
            exit 1
        fi
    done
    echo $port
}

# 检查预训练模型
check_models() {
    log_info "检查预训练模型..."
    if [ ! -d "pretrained_models/Fun-Audio-Chat-8B" ]; then
        log_error "未找到模型: pretrained_models/Fun-Audio-Chat-8B"
        log_info "请先下载模型:"
        echo "  huggingface-cli download FunAudioLLM/Fun-Audio-Chat-8B --local-dir ./pretrained_models/Fun-Audio-Chat-8B"
        echo "  huggingface-cli download FunAudioLLM/Fun-CosyVoice3-0.5B-2512 --local-dir ./pretrained_models/Fun-CosyVoice3-0.5B-2512"
        exit 1
    fi
    if [ ! -d "pretrained_models/Fun-CosyVoice3-0.5B-2512" ]; then
        log_warn "未找到 TTS 模型: pretrained_models/Fun-CosyVoice3-0.5B-2512"
        log_warn "语音合成功能可能不可用"
    fi
    log_info "模型检查通过"
}

# 创建必要目录
create_dirs() {
    mkdir -p saves output logs pretrained_models
}

# 复制环境配置
setup_env() {
    if [ ! -f ".env" ]; then
        cp .env.example .env
        log_info "已创建 .env 配置文件"
    fi
}

# 主函数
main() {
    echo -e "${BLUE}========================================${NC}"
    echo -e "${BLUE}   Fun-Audio-Chat 启动脚本${NC}"
    echo -e "${BLUE}========================================${NC}"
    echo ""
    
    # 环境检查
    check_nvidia_docker
    select_gpu
    create_dirs
    setup_env
    check_models
    
    # 查找可用端口
    PORT=$(find_available_port 8000)
    MCP_PORT=$(find_available_port 8001)
    
    export PORT
    export MCP_PORT
    export HOST_IP=0.0.0.0
    
    # 更新 .env 文件
    sed -i "s/^PORT=.*/PORT=$PORT/" .env 2>/dev/null || true
    sed -i "s/^MCP_PORT=.*/MCP_PORT=$MCP_PORT/" .env 2>/dev/null || true
    sed -i "s/^NVIDIA_VISIBLE_DEVICES=.*/NVIDIA_VISIBLE_DEVICES=$NVIDIA_VISIBLE_DEVICES/" .env 2>/dev/null || true
    sed -i "s/^CUDA_VISIBLE_DEVICES=.*/CUDA_VISIBLE_DEVICES=$CUDA_VISIBLE_DEVICES/" .env 2>/dev/null || true
    
    echo ""
    log_info "启动配置:"
    echo -e "  GPU: ${GREEN}$NVIDIA_VISIBLE_DEVICES${NC}"
    echo -e "  API/UI 端口: ${GREEN}$PORT${NC}"
    echo -e "  MCP 端口: ${GREEN}$MCP_PORT${NC}"
    echo ""
    
    # 构建并启动
    log_info "构建 Docker 镜像..."
    docker-compose build
    
    log_info "启动服务..."
    docker-compose up -d
    
    echo ""
    echo -e "${GREEN}========================================${NC}"
    echo -e "${GREEN}   服务启动成功!${NC}"
    echo -e "${GREEN}========================================${NC}"
    echo ""
    echo -e "访问地址:"
    echo -e "  🌐 Web UI:     ${BLUE}http://0.0.0.0:$PORT${NC}"
    echo -e "  📚 API 文档:   ${BLUE}http://0.0.0.0:$PORT/docs${NC} (FastAPI Swagger)"
    echo -e "  📖 ReDoc:      ${BLUE}http://0.0.0.0:$PORT/redoc${NC}"
    echo -e "  🔧 MCP 服务:   ${BLUE}http://0.0.0.0:$MCP_PORT${NC}"
    echo -e "  ❤️  健康检查:  ${BLUE}http://0.0.0.0:$PORT/health${NC}"
    echo ""
    echo -e "查看日志: ${YELLOW}docker-compose logs -f${NC}"
    echo -e "停止服务: ${YELLOW}docker-compose down${NC}"
    echo ""
}

# 运行
main "$@"
