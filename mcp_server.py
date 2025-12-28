#!/usr/bin/env python3
# Copyright (c) 2025, Fun-Audio-Chat MCP Server
"""
Fun-Audio-Chat MCP (Model Context Protocol) 服务器
提供程序化访问接口，支持 Claude/Kiro 等 AI 助手调用
"""

import os
import sys
import json
import uuid
from typing import Optional, List, Dict, Any
from pathlib import Path

from fastmcp import FastMCP

# 确保可以导入项目模块
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

mcp = FastMCP("fun-audio-chat", description="大型音频语言模型 - 支持语音转文本、语音对话、函数调用")

# 延迟导入，避免启动时加载模型
_gpu_manager = None

def get_gpu_manager():
    global _gpu_manager
    if _gpu_manager is None:
        from app import gpu_manager
        _gpu_manager = gpu_manager
    return _gpu_manager


@mcp.tool()
def speech_to_text(
    audio_path: str,
    instruction: Optional[str] = None
) -> Dict[str, Any]:
    """
    语音转文本 (Speech to Text)
    
    将音频文件转换为文本，支持附加指令进行特定处理。
    
    Args:
        audio_path: 音频文件的绝对路径 (支持 wav/mp3/flac)
        instruction: 可选的附加指令，如 "请总结这段话" 或 "翻译成英文"
    
    Returns:
        包含转换结果的字典:
        - text: 转换后的文本
        - mode: 处理模式 (s2t)
        - status: 处理状态
    
    Example:
        >>> speech_to_text("/path/to/audio.wav")
        {"text": "你好，这是一段测试音频", "mode": "s2t", "status": "success"}
    """
    try:
        if not os.path.exists(audio_path):
            return {"status": "error", "error": f"文件不存在: {audio_path}"}
        
        from app import process_audio_s2t
        result = process_audio_s2t(audio_path, instruction)
        result["status"] = "success"
        
        # 处理完成后释放显存
        get_gpu_manager().force_offload()
        
        return result
    except Exception as e:
        get_gpu_manager().force_offload()
        return {"status": "error", "error": str(e)}


@mcp.tool()
def speech_to_speech(
    audio_path: str,
    output_path: Optional[str] = None,
    max_tokens: int = 2048
) -> Dict[str, Any]:
    """
    语音对话 (Speech to Speech)
    
    输入语音，生成文本回复和语音回复。
    
    Args:
        audio_path: 输入音频文件的绝对路径
        output_path: 输出音频文件路径 (可选，不指定则不生成音频)
        max_tokens: 最大生成token数 (默认2048)
    
    Returns:
        包含处理结果的字典:
        - text: 生成的文本回复
        - audio_path: 生成的音频文件路径 (如果指定了output_path)
        - mode: 处理模式 (s2s)
        - status: 处理状态
    
    Example:
        >>> speech_to_speech("/path/to/input.wav", "/path/to/output.wav")
        {"text": "你好！有什么可以帮助你的？", "audio_path": "/path/to/output.wav", "status": "success"}
    """
    try:
        if not os.path.exists(audio_path):
            return {"status": "error", "error": f"文件不存在: {audio_path}"}
        
        from app import process_audio_s2s
        result = process_audio_s2s(audio_path, output_path, max_tokens)
        result["status"] = "success"
        
        get_gpu_manager().force_offload()
        return result
    except Exception as e:
        get_gpu_manager().force_offload()
        return {"status": "error", "error": str(e)}


@mcp.tool()
def function_calling(
    audio_path: str,
    tools: List[Dict[str, Any]]
) -> Dict[str, Any]:
    """
    语音函数调用 (Speech Function Calling)
    
    根据语音指令调用指定的函数/工具。
    
    Args:
        audio_path: 音频文件的绝对路径
        tools: 工具定义列表，每个工具包含 type 和 function 字段
    
    Returns:
        包含函数调用结果的字典:
        - text: 模型生成的函数调用 (XML格式)
        - mode: 处理模式 (function_calling)
        - status: 处理状态
    
    Example:
        >>> tools = [{"type": "function", "function": {"name": "get_weather", "description": "查询天气"}}]
        >>> function_calling("/path/to/audio.wav", tools)
        {"text": "<tool_call>{\"name\": \"get_weather\", \"arguments\": {\"location\": \"北京\"}}</tool_call>", "status": "success"}
    """
    try:
        if not os.path.exists(audio_path):
            return {"status": "error", "error": f"文件不存在: {audio_path}"}
        
        from app import process_audio_s2t
        result = process_audio_s2t(audio_path, tools=tools)
        result["status"] = "success"
        
        get_gpu_manager().force_offload()
        return result
    except Exception as e:
        get_gpu_manager().force_offload()
        return {"status": "error", "error": str(e)}


@mcp.tool()
def get_gpu_status() -> Dict[str, Any]:
    """
    获取GPU状态
    
    查询当前GPU使用情况，包括显存占用、模型加载状态等。
    
    Returns:
        GPU状态信息:
        - model_loaded: 主模型是否已加载
        - tts_loaded: TTS模型是否已加载
        - device: 使用的设备
        - gpu: GPU详细信息 (显存等)
    
    Example:
        >>> get_gpu_status()
        {"model_loaded": true, "device": "cuda", "gpu": {"memory_allocated": "12.5 GB"}}
    """
    try:
        return get_gpu_manager().get_status()
    except Exception as e:
        return {"status": "error", "error": str(e)}


@mcp.tool()
def release_gpu_memory() -> Dict[str, str]:
    """
    释放GPU显存
    
    卸载所有模型，释放GPU显存。适用于长时间不使用时节省资源。
    
    Returns:
        操作结果:
        - status: 操作状态
        - message: 操作信息
    
    Example:
        >>> release_gpu_memory()
        {"status": "success", "message": "GPU memory released"}
    """
    try:
        get_gpu_manager().force_offload()
        return {"status": "success", "message": "GPU memory released"}
    except Exception as e:
        return {"status": "error", "error": str(e)}


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=8001)
    args = parser.parse_args()
    
    print(f"Starting Fun-Audio-Chat MCP Server on port {args.port}")
    mcp.run(transport="stdio")
