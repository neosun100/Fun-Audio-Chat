# Fun-Audio-Chat MCP 使用指南

## 概述

Fun-Audio-Chat 提供 MCP (Model Context Protocol) 接口，允许 AI 助手（如 Claude、Kiro）直接调用语音处理功能。

## 配置方法

### 1. Claude Desktop 配置

编辑 `~/.config/claude/claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "fun-audio-chat": {
      "command": "python",
      "args": ["/path/to/Fun-Audio-Chat/mcp_server.py"],
      "env": {
        "GPU_IDLE_TIMEOUT": "600",
        "MODEL_PATH": "/path/to/pretrained_models/Fun-Audio-Chat-8B"
      }
    }
  }
}
```

### 2. Kiro CLI 配置

```json
{
  "mcpServers": {
    "fun-audio-chat": {
      "command": "python",
      "args": ["mcp_server.py"],
      "cwd": "/path/to/Fun-Audio-Chat"
    }
  }
}
```

### 3. Docker 内使用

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

## 可用工具

### 1. speech_to_text - 语音转文本

将音频文件转换为文本。

**参数:**
- `audio_path` (必需): 音频文件绝对路径
- `instruction` (可选): 附加指令

**示例:**
```python
result = speech_to_text(
    audio_path="/path/to/audio.wav",
    instruction="请总结这段话的主要内容"
)
# 返回: {"text": "...", "mode": "s2t", "status": "success"}
```

### 2. speech_to_speech - 语音对话

输入语音，生成文本和语音回复。

**参数:**
- `audio_path` (必需): 输入音频路径
- `output_path` (可选): 输出音频路径
- `max_tokens` (可选): 最大生成token数，默认2048

**示例:**
```python
result = speech_to_speech(
    audio_path="/path/to/input.wav",
    output_path="/path/to/output.wav",
    max_tokens=2048
)
# 返回: {"text": "...", "audio_path": "...", "status": "success"}
```

### 3. function_calling - 语音函数调用

根据语音指令调用指定函数。

**参数:**
- `audio_path` (必需): 音频文件路径
- `tools` (必需): 工具定义列表

**示例:**
```python
tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "查询天气",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "地点"}
                }
            }
        }
    }
]
result = function_calling(audio_path="/path/to/audio.wav", tools=tools)
# 返回: {"text": "<tool_call>...</tool_call>", "status": "success"}
```

### 4. get_gpu_status - GPU状态查询

查询当前GPU使用情况。

**示例:**
```python
status = get_gpu_status()
# 返回: {"model_loaded": true, "device": "cuda", "gpu": {...}}
```

### 5. release_gpu_memory - 释放显存

卸载模型，释放GPU显存。

**示例:**
```python
result = release_gpu_memory()
# 返回: {"status": "success", "message": "GPU memory released"}
```

## MCP vs API 对比

| 特性 | MCP | REST API |
|------|-----|----------|
| 调用方式 | AI助手直接调用 | HTTP请求 |
| 文件传输 | 本地路径 | 上传文件 |
| 适用场景 | AI工作流集成 | Web应用/脚本 |
| 实时性 | 同步调用 | 支持异步 |

## 注意事项

1. **文件路径**: MCP 使用本地文件路径，确保路径可访问
2. **GPU管理**: 每次调用后自动释放显存，避免资源占用
3. **超时设置**: 通过 `GPU_IDLE_TIMEOUT` 环境变量控制自动卸载时间
4. **错误处理**: 所有工具返回 `status` 字段，检查是否为 `success`

## 故障排除

### 模型加载失败
```bash
# 检查模型路径
ls -la pretrained_models/Fun-Audio-Chat-8B/

# 检查GPU状态
nvidia-smi
```

### MCP连接失败
```bash
# 测试MCP服务器
python mcp_server.py

# 检查日志
docker logs fun-audio-chat
```
