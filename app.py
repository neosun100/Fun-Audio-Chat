#!/usr/bin/env python3
# Copyright (c) 2025, Fun-Audio-Chat Docker Service
"""
Fun-Audio-Chat 统一服务入口 (FastAPI 异步版)
支持: UI界面 / REST API / WebSocket / MCP协议
"""

import os
import sys
import json
import time
import uuid
import asyncio
from typing import Optional, Dict, Any, List
from pathlib import Path
from contextlib import asynccontextmanager

import torch
import torchaudio
import librosa
import numpy as np

from fastapi import FastAPI, File, UploadFile, Form, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Register model
from funaudiochat.register import register_funaudiochat
register_funaudiochat()

from transformers import AutoConfig, AutoProcessor, AutoModelForSeq2SeqLM
from utils.constant import (
    DEFAULT_S2T_PROMPT, DEFAULT_S2M_PROMPT, SPOKEN_S2M_PROMPT,
    AUDIO_TEMPLATE, FUNCTION_CALLING_PROMPT,
    DEFAULT_SP_GEN_KWARGS, DEFAULT_S2M_GEN_KWARGS
)


# ============= GPU Manager (Async) =============
class GPUManager:
    """GPU资源管理器 - 异步版本"""
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        self.model = None
        self.processor = None
        self.tts_model = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.last_used = 0
        self.idle_timeout = int(os.environ.get('GPU_IDLE_TIMEOUT', 600))
        self._lock = asyncio.Lock()
    
    async def _offload_model(self):
        if self.model:
            del self.model
            self.model = None
        if self.tts_model:
            del self.tts_model
            self.tts_model = None
        torch.cuda.empty_cache()
        print("[GPU] Models offloaded, VRAM released")
    
    async def get_model(self):
        async with self._lock:
            self.last_used = time.time()
            if self.model is None:
                await self._load_model()
            return self.model, self.processor
    
    async def _load_model(self):
        model_path = os.environ.get('MODEL_PATH', 'pretrained_models/Fun-Audio-Chat-8B')
        print(f"[GPU] Loading model from {model_path}...")
        loop = asyncio.get_event_loop()
        
        def _load():
            config = AutoConfig.from_pretrained(model_path)
            processor = AutoProcessor.from_pretrained(model_path)
            model = AutoModelForSeq2SeqLM.from_pretrained(
                model_path, config=config, torch_dtype=torch.bfloat16, device_map=self.device
            )
            return model, processor
        
        self.model, self.processor = await loop.run_in_executor(None, _load)
        print(f"[GPU] Model loaded on {self.device}")
    
    async def get_tts_model(self):
        async with self._lock:
            self.last_used = time.time()
            if self.tts_model is None:
                await self._load_tts_model()
            return self.tts_model
    
    async def _load_tts_model(self):
        from utils.cosyvoice_detokenizer import get_audio_detokenizer
        print("[GPU] Loading TTS model...")
        loop = asyncio.get_event_loop()
        self.tts_model = await loop.run_in_executor(None, get_audio_detokenizer)
        print("[GPU] TTS model loaded")
    
    async def force_offload(self):
        async with self._lock:
            await self._offload_model()
    
    def get_status(self) -> Dict:
        gpu_info = {}
        if torch.cuda.is_available():
            gpu_info = {
                'device': torch.cuda.get_device_name(0),
                'memory_allocated': f"{torch.cuda.memory_allocated()/1024**3:.2f} GB",
                'memory_reserved': f"{torch.cuda.memory_reserved()/1024**3:.2f} GB",
            }
        return {
            'model_loaded': self.model is not None,
            'tts_loaded': self.tts_model is not None,
            'device': self.device,
            'idle_timeout': self.idle_timeout,
            'last_used': time.time() - self.last_used if self.last_used else None,
            'gpu': gpu_info
        }

gpu_manager = GPUManager()


# ============= Lifespan =============
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: 启动空闲检查任务
    async def idle_checker():
        while True:
            await asyncio.sleep(60)
            if gpu_manager.model and (time.time() - gpu_manager.last_used) > gpu_manager.idle_timeout:
                await gpu_manager.force_offload()
    
    task = asyncio.create_task(idle_checker())
    yield
    # Shutdown
    task.cancel()
    await gpu_manager.force_offload()


# ============= FastAPI App =============
app = FastAPI(
    title="Fun-Audio-Chat API",
    description="大型音频语言模型 API - 支持语音转文本、语音对话、函数调用",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_FOLDER = Path(os.environ.get('UPLOAD_FOLDER', './uploads'))
OUTPUT_FOLDER = Path(os.environ.get('OUTPUT_FOLDER', './output'))
UPLOAD_FOLDER.mkdir(parents=True, exist_ok=True)
OUTPUT_FOLDER.mkdir(parents=True, exist_ok=True)


# ============= Pydantic Models =============
class S2TResponse(BaseModel):
    text: str
    mode: str
    status: str = "success"

class S2SResponse(BaseModel):
    text: str
    mode: str
    audio_path: Optional[str] = None
    status: str = "success"

class GPUStatus(BaseModel):
    model_loaded: bool
    tts_loaded: bool
    device: str
    idle_timeout: int
    last_used: Optional[float]
    gpu: Dict[str, str]


# ============= Core Functions (Async) =============
async def process_audio_s2t(audio_path: str, instruction: Optional[str] = None, 
                            tools: Optional[List[Dict]] = None) -> Dict:
    """Speech to Text processing (async)"""
    model, processor = await gpu_manager.get_model()
    
    loop = asyncio.get_event_loop()
    
    def _inference():
        model.sp_gen_kwargs.update({'text_greedy': True, 'disable_speech': True})
        audio = [librosa.load(audio_path, sr=16000)[0]]
        
        if tools:
            tools_def = "\n".join([json.dumps(t, ensure_ascii=False) for t in tools])
            system_prompt = FUNCTION_CALLING_PROMPT.replace("{tools_definition}", tools_def)
        else:
            system_prompt = DEFAULT_S2T_PROMPT
        
        content = AUDIO_TEMPLATE + (f"\n{instruction}" if instruction else "")
        conversation = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": content},
        ]
        
        text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
        inputs = processor(text=text, audio=audio, return_tensors="pt", return_token_type_ids=False).to(model.device)
        generate_ids, _ = model.generate(**inputs)
        generate_ids = generate_ids[:, inputs.input_ids.size(1):]
        return processor.decode(generate_ids[0], skip_special_tokens=True)
    
    result = await loop.run_in_executor(None, _inference)
    return {'text': result, 'mode': 'function_calling' if tools else 's2t'}


async def process_audio_s2s(audio_path: str, output_path: Optional[str] = None,
                            max_tokens: int = 2048) -> Dict:
    """Speech to Speech processing (async)"""
    model, processor = await gpu_manager.get_model()
    
    loop = asyncio.get_event_loop()
    
    def _inference():
        sp_gen_kwargs = DEFAULT_SP_GEN_KWARGS.copy()
        sp_gen_kwargs['text_greedy'] = True
        gen_kwargs = DEFAULT_S2M_GEN_KWARGS.copy()
        gen_kwargs['max_new_tokens'] = max_tokens
        model.sp_gen_kwargs.update(sp_gen_kwargs)
        
        audio = [librosa.load(audio_path, sr=16000)[0]]
        conversation = [
            {"role": "system", "content": SPOKEN_S2M_PROMPT},
            {"role": "user", "content": AUDIO_TEMPLATE},
        ]
        
        text = processor.apply_chat_template(conversation, add_generation_prompt=True, tokenize=False)
        inputs = processor(text=text, audio=audio, return_tensors="pt", return_token_type_ids=False).to(model.device)
        generate_ids, audio_ids = model.generate(**inputs, **gen_kwargs)
        generate_ids = generate_ids[:, inputs.input_ids.size(1):]
        generate_text = processor.decode(generate_ids[0], skip_special_tokens=True)
        return generate_text, audio_ids
    
    generate_text, audio_ids = await loop.run_in_executor(None, _inference)
    result = {'text': generate_text, 'mode': 's2s'}
    
    if output_path:
        try:
            from utils.cosyvoice_detokenizer import get_audio_detokenizer, token2wav
            tts_model = await gpu_manager.get_tts_model()
            
            def _tts():
                token_list = [t for t in audio_ids[0].tolist() if 0 <= t < 6561]
                speech = token2wav(tts_model, token_list)
                torchaudio.save(output_path, speech.cpu(), tts_model.sample_rate)
                return output_path
            
            result['audio_path'] = await loop.run_in_executor(None, _tts)
        except Exception as e:
            result['tts_error'] = str(e)
    
    return result


# ============= API Routes =============
@app.get("/health")
async def health():
    """健康检查"""
    return {"status": "healthy", "gpu": gpu_manager.get_status()}


@app.get("/api/gpu/status", response_model=GPUStatus)
async def gpu_status():
    """GPU状态查询"""
    return gpu_manager.get_status()


@app.post("/api/gpu/offload")
async def gpu_offload():
    """释放GPU显存"""
    await gpu_manager.force_offload()
    return {"status": "offloaded", "message": "GPU memory released"}


@app.post("/api/s2t", response_model=S2TResponse)
async def api_s2t(
    audio: UploadFile = File(..., description="音频文件 (wav/mp3/flac)"),
    instruction: Optional[str] = Form(None, description="附加指令")
):
    """语音转文本"""
    filename = f"{uuid.uuid4()}_{audio.filename}"
    filepath = UPLOAD_FOLDER / filename
    
    try:
        content = await audio.read()
        filepath.write_bytes(content)
        result = await process_audio_s2t(str(filepath), instruction)
        return S2TResponse(**result, status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if filepath.exists():
            filepath.unlink()


@app.post("/api/s2s", response_model=S2SResponse)
async def api_s2s(
    audio: UploadFile = File(..., description="音频文件"),
    max_tokens: int = Form(2048, description="最大生成token数")
):
    """语音对话 (语音转语音)"""
    filename = f"{uuid.uuid4()}_{audio.filename}"
    filepath = UPLOAD_FOLDER / filename
    output_path = OUTPUT_FOLDER / f"output_{uuid.uuid4()}.wav"
    
    try:
        content = await audio.read()
        filepath.write_bytes(content)
        result = await process_audio_s2s(str(filepath), str(output_path), max_tokens)
        return S2SResponse(**result, status="success")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if filepath.exists():
            filepath.unlink()


@app.post("/api/function_call")
async def api_function_call(
    audio: UploadFile = File(...),
    tools: str = Form(..., description="JSON格式的工具定义")
):
    """语音函数调用"""
    try:
        tools_list = json.loads(tools)
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="Invalid tools JSON")
    
    filename = f"{uuid.uuid4()}_{audio.filename}"
    filepath = UPLOAD_FOLDER / filename
    
    try:
        content = await audio.read()
        filepath.write_bytes(content)
        result = await process_audio_s2t(str(filepath), tools=tools_list)
        return {**result, "status": "success"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if filepath.exists():
            filepath.unlink()


@app.get("/api/output/{filename}")
async def get_output(filename: str):
    """获取生成的音频文件"""
    filepath = OUTPUT_FOLDER / filename
    if not filepath.exists():
        raise HTTPException(status_code=404, detail="File not found")
    return FileResponse(filepath, media_type="audio/wav")


# ============= WebSocket (流式语音) =============
@app.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """WebSocket 流式语音处理"""
    await websocket.accept()
    try:
        while True:
            data = await websocket.receive_bytes()
            # TODO: 实现流式处理逻辑
            await websocket.send_json({"status": "received", "size": len(data)})
    except WebSocketDisconnect:
        pass


# ============= UI =============
UI_HTML = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Fun-Audio-Chat</title>
    <style>
        :root { --bg: #1a1a2e; --card: #16213e; --accent: #0f3460; --text: #e8e8e8; --primary: #e94560; }
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; background: var(--bg); color: var(--text); min-height: 100vh; }
        .container { max-width: 900px; margin: 0 auto; padding: 20px; }
        h1 { text-align: center; margin: 20px 0; color: var(--primary); }
        .card { background: var(--card); border-radius: 12px; padding: 24px; margin: 16px 0; }
        .tabs { display: flex; gap: 8px; margin-bottom: 20px; }
        .tab { padding: 12px 24px; background: var(--accent); border: none; color: var(--text); border-radius: 8px; cursor: pointer; transition: all 0.2s; }
        .tab.active { background: var(--primary); }
        .tab:hover { opacity: 0.9; }
        .form-group { margin: 16px 0; }
        label { display: block; margin-bottom: 8px; font-weight: 500; }
        input, select, textarea { width: 100%; padding: 12px; border: 1px solid var(--accent); border-radius: 8px; background: var(--bg); color: var(--text); }
        button { padding: 12px 24px; background: var(--primary); border: none; color: white; border-radius: 8px; cursor: pointer; font-size: 16px; transition: all 0.2s; }
        button:hover { opacity: 0.9; transform: translateY(-1px); }
        button:disabled { opacity: 0.5; cursor: not-allowed; transform: none; }
        .result { background: var(--bg); padding: 16px; border-radius: 8px; margin-top: 16px; white-space: pre-wrap; }
        .status { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: var(--accent); border-radius: 8px; margin-bottom: 16px; }
        .progress { height: 4px; background: var(--accent); border-radius: 2px; overflow: hidden; margin-top: 8px; }
        .progress-bar { height: 100%; background: var(--primary); width: 0; transition: width 0.3s; }
        .hidden { display: none; }
        audio { width: 100%; margin-top: 12px; }
        .badge { background: var(--primary); padding: 4px 8px; border-radius: 4px; font-size: 12px; margin-left: 8px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎙️ Fun-Audio-Chat <span class="badge">FastAPI</span></h1>
        <div class="status">
            <span id="gpuStatus">GPU: 检测中...</span>
            <button onclick="offloadGPU()">释放显存</button>
        </div>
        <div class="tabs">
            <button class="tab active" onclick="switchTab('s2t')">语音转文本</button>
            <button class="tab" onclick="switchTab('s2s')">语音对话</button>
            <button class="tab" onclick="switchTab('fc')">函数调用</button>
        </div>
        <div class="card" id="s2tPanel">
            <h3>语音转文本 (S2T)</h3>
            <div class="form-group">
                <label>上传音频文件</label>
                <input type="file" id="s2tAudio" accept="audio/*">
            </div>
            <div class="form-group">
                <label>附加指令 (可选)</label>
                <input type="text" id="s2tInstruction" placeholder="例如: 请总结这段话">
            </div>
            <button onclick="processS2T()" id="s2tBtn">开始处理</button>
            <div class="progress"><div class="progress-bar" id="s2tProgress"></div></div>
            <div class="result hidden" id="s2tResult"></div>
        </div>
        <div class="card hidden" id="s2sPanel">
            <h3>语音对话 (S2S)</h3>
            <div class="form-group">
                <label>上传音频文件</label>
                <input type="file" id="s2sAudio" accept="audio/*">
            </div>
            <div class="form-group">
                <label>最大Token数</label>
                <input type="number" id="s2sMaxTokens" value="2048" min="128" max="4096">
            </div>
            <button onclick="processS2S()" id="s2sBtn">开始对话</button>
            <div class="progress"><div class="progress-bar" id="s2sProgress"></div></div>
            <div class="result hidden" id="s2sResult"></div>
            <audio id="s2sAudioOutput" controls class="hidden"></audio>
        </div>
        <div class="card hidden" id="fcPanel">
            <h3>语音函数调用</h3>
            <div class="form-group">
                <label>上传音频文件</label>
                <input type="file" id="fcAudio" accept="audio/*">
            </div>
            <div class="form-group">
                <label>工具定义 (JSON)</label>
                <textarea id="fcTools" rows="6">[{"type":"function","function":{"name":"get_weather","description":"查询天气","parameters":{"type":"object","properties":{"location":{"type":"string"}}}}}]</textarea>
            </div>
            <button onclick="processFC()" id="fcBtn">执行调用</button>
            <div class="progress"><div class="progress-bar" id="fcProgress"></div></div>
            <div class="result hidden" id="fcResult"></div>
        </div>
    </div>
    <script>
        function switchTab(tab) {
            document.querySelectorAll('.tab').forEach((t,i) => t.classList.toggle('active', ['s2t','s2s','fc'][i]===tab));
            document.querySelectorAll('.card').forEach(c => c.classList.add('hidden'));
            document.getElementById(tab+'Panel').classList.remove('hidden');
        }
        async function checkGPU() {
            try {
                const r = await fetch('/api/gpu/status');
                const d = await r.json();
                document.getElementById('gpuStatus').textContent = d.model_loaded ? 
                    `GPU: ${d.gpu?.device || 'N/A'} | 已用: ${d.gpu?.memory_allocated || 'N/A'}` : 'GPU: 模型未加载';
            } catch(e) { document.getElementById('gpuStatus').textContent = 'GPU: 连接失败'; }
        }
        async function offloadGPU() {
            await fetch('/api/gpu/offload', {method:'POST'});
            checkGPU();
        }
        async function processS2T() {
            const file = document.getElementById('s2tAudio').files[0];
            if (!file) return alert('请选择音频文件');
            const fd = new FormData();
            fd.append('audio', file);
            const inst = document.getElementById('s2tInstruction').value;
            if (inst) fd.append('instruction', inst);
            document.getElementById('s2tBtn').disabled = true;
            document.getElementById('s2tProgress').style.width = '50%';
            try {
                const r = await fetch('/api/s2t', {method:'POST', body:fd});
                const d = await r.json();
                document.getElementById('s2tResult').textContent = d.text || JSON.stringify(d);
                document.getElementById('s2tResult').classList.remove('hidden');
            } catch(e) { alert('处理失败: '+e); }
            document.getElementById('s2tBtn').disabled = false;
            document.getElementById('s2tProgress').style.width = '100%';
        }
        async function processS2S() {
            const file = document.getElementById('s2sAudio').files[0];
            if (!file) return alert('请选择音频文件');
            const fd = new FormData();
            fd.append('audio', file);
            fd.append('max_tokens', document.getElementById('s2sMaxTokens').value);
            document.getElementById('s2sBtn').disabled = true;
            document.getElementById('s2sProgress').style.width = '50%';
            try {
                const r = await fetch('/api/s2s', {method:'POST', body:fd});
                const d = await r.json();
                document.getElementById('s2sResult').textContent = d.text || JSON.stringify(d);
                document.getElementById('s2sResult').classList.remove('hidden');
                if (d.audio_path) {
                    document.getElementById('s2sAudioOutput').src = '/api/output/' + d.audio_path.split('/').pop();
                    document.getElementById('s2sAudioOutput').classList.remove('hidden');
                }
            } catch(e) { alert('处理失败: '+e); }
            document.getElementById('s2sBtn').disabled = false;
            document.getElementById('s2sProgress').style.width = '100%';
        }
        async function processFC() {
            const file = document.getElementById('fcAudio').files[0];
            if (!file) return alert('请选择音频文件');
            const fd = new FormData();
            fd.append('audio', file);
            fd.append('tools', document.getElementById('fcTools').value);
            document.getElementById('fcBtn').disabled = true;
            document.getElementById('fcProgress').style.width = '50%';
            try {
                const r = await fetch('/api/function_call', {method:'POST', body:fd});
                const d = await r.json();
                document.getElementById('fcResult').textContent = d.text || JSON.stringify(d, null, 2);
                document.getElementById('fcResult').classList.remove('hidden');
            } catch(e) { alert('处理失败: '+e); }
            document.getElementById('fcBtn').disabled = false;
            document.getElementById('fcProgress').style.width = '100%';
        }
        checkGPU(); setInterval(checkGPU, 30000);
    </script>
</body>
</html>'''

@app.get("/", response_class=HTMLResponse)
async def index():
    """Web UI首页"""
    return UI_HTML


# ============= Main Entry =============
if __name__ == '__main__':
    import uvicorn
    import argparse
    
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=8000)
    parser.add_argument('--workers', type=int, default=1)
    args = parser.parse_args()
    
    print(f"Starting Fun-Audio-Chat (FastAPI) on http://{args.host}:{args.port}")
    print(f"API Docs: http://{args.host}:{args.port}/docs")
    
    uvicorn.run("app:app", host=args.host, port=args.port, workers=args.workers, reload=False)
