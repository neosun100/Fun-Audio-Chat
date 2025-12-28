# Copyright (c) 2025, Fun-Audio-Chat Docker Service
"""
Fun-Audio-Chat 统一服务入口
支持: UI界面 / REST API / MCP协议
"""

import os
import sys
import json
import time
import uuid
import asyncio
import threading
from typing import Optional, Dict, Any, List
from pathlib import Path

# Flask imports
from flask import Flask, request, jsonify, send_from_directory, Response
from flask_cors import CORS
from flasgger import Swagger
from werkzeug.utils import secure_filename

# Torch imports
import torch
import torchaudio
import librosa
import numpy as np

# Register model
from funaudiochat.register import register_funaudiochat
register_funaudiochat()

from transformers import AutoConfig, AutoProcessor, AutoModelForSeq2SeqLM
from utils.constant import (
    DEFAULT_S2T_PROMPT, DEFAULT_S2M_PROMPT, SPOKEN_S2M_PROMPT,
    AUDIO_TEMPLATE, FUNCTION_CALLING_PROMPT,
    DEFAULT_SP_GEN_KWARGS, DEFAULT_S2M_GEN_KWARGS
)

# ============= GPU Manager =============
class GPUManager:
    """GPU资源管理器 - 支持自动卸载"""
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
        self.lock = threading.Lock()
        self._start_idle_checker()
    
    def _start_idle_checker(self):
        def checker():
            while True:
                time.sleep(60)
                with self.lock:
                    if self.model and (time.time() - self.last_used) > self.idle_timeout:
                        self._offload_model()
        t = threading.Thread(target=checker, daemon=True)
        t.start()
    
    def _offload_model(self):
        if self.model:
            del self.model
            self.model = None
        if self.tts_model:
            del self.tts_model
            self.tts_model = None
        torch.cuda.empty_cache()
        print("[GPU] Models offloaded, VRAM released")
    
    def get_model(self):
        with self.lock:
            self.last_used = time.time()
            if self.model is None:
                self._load_model()
            return self.model, self.processor
    
    def _load_model(self):
        model_path = os.environ.get('MODEL_PATH', 'pretrained_models/Fun-Audio-Chat-8B')
        print(f"[GPU] Loading model from {model_path}...")
        config = AutoConfig.from_pretrained(model_path)
        self.processor = AutoProcessor.from_pretrained(model_path)
        self.model = AutoModelForSeq2SeqLM.from_pretrained(
            model_path, config=config, torch_dtype=torch.bfloat16, device_map=self.device
        )
        print(f"[GPU] Model loaded on {self.device}")
    
    def get_tts_model(self):
        with self.lock:
            self.last_used = time.time()
            if self.tts_model is None:
                self._load_tts_model()
            return self.tts_model
    
    def _load_tts_model(self):
        from utils.cosyvoice_detokenizer import get_audio_detokenizer
        print("[GPU] Loading TTS model...")
        self.tts_model = get_audio_detokenizer()
        print("[GPU] TTS model loaded")
    
    def force_offload(self):
        with self.lock:
            self._offload_model()
    
    def get_status(self) -> Dict:
        with self.lock:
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

# ============= Flask App =============
app = Flask(__name__, static_folder='static', static_url_path='')
CORS(app)

swagger_config = {
    "headers": [],
    "specs": [{"endpoint": "apispec", "route": "/apispec.json"}],
    "static_url_path": "/flasgger_static",
    "swagger_ui": True,
    "specs_route": "/docs"
}
swagger_template = {
    "info": {
        "title": "Fun-Audio-Chat API",
        "description": "大型音频语言模型 API - 支持语音转文本、语音对话",
        "version": "1.0.0"
    }
}
swagger = Swagger(app, config=swagger_config, template=swagger_template)

UPLOAD_FOLDER = '/app/uploads'
OUTPUT_FOLDER = '/app/output'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# Task storage
tasks: Dict[str, Dict] = {}


# ============= Core Functions =============
def process_audio_s2t(audio_path: str, instruction: Optional[str] = None, 
                      tools: Optional[List[Dict]] = None) -> Dict:
    """Speech to Text processing"""
    model, processor = gpu_manager.get_model()
    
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
    result = processor.decode(generate_ids[0], skip_special_tokens=True)
    
    return {'text': result, 'mode': 'function_calling' if tools else 's2t'}


def process_audio_s2s(audio_path: str, output_path: Optional[str] = None,
                      max_tokens: int = 2048) -> Dict:
    """Speech to Speech processing"""
    model, processor = gpu_manager.get_model()
    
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
    generate_audio = processor.speech_tokenizer.decode(audio_ids[0])
    
    result = {'text': generate_text, 'audio_tokens': generate_audio, 'mode': 's2s'}
    
    # Generate audio if TTS available
    if output_path:
        try:
            from utils.cosyvoice_detokenizer import get_audio_detokenizer, token2wav
            token_list = [t for t in audio_ids[0].tolist() if 0 <= t < 6561]
            tts_model = gpu_manager.get_tts_model()
            speech = token2wav(tts_model, token_list)
            torchaudio.save(output_path, speech.cpu(), tts_model.sample_rate)
            result['audio_path'] = output_path
        except Exception as e:
            result['tts_error'] = str(e)
    
    return result


# ============= API Routes =============
@app.route('/health')
def health():
    """健康检查
    ---
    tags: [System]
    responses:
      200:
        description: 服务正常
    """
    return jsonify({'status': 'healthy', 'gpu': gpu_manager.get_status()})


@app.route('/api/gpu/status')
def gpu_status():
    """GPU状态查询
    ---
    tags: [System]
    responses:
      200:
        description: GPU状态信息
    """
    return jsonify(gpu_manager.get_status())


@app.route('/api/gpu/offload', methods=['POST'])
def gpu_offload():
    """释放GPU显存
    ---
    tags: [System]
    responses:
      200:
        description: 显存已释放
    """
    gpu_manager.force_offload()
    return jsonify({'status': 'offloaded', 'message': 'GPU memory released'})


@app.route('/api/s2t', methods=['POST'])
def api_s2t():
    """语音转文本
    ---
    tags: [Audio Processing]
    consumes: [multipart/form-data]
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
        description: 音频文件 (wav/mp3/flac)
      - name: instruction
        in: formData
        type: string
        required: false
        description: 附加指令
    responses:
      200:
        description: 转换成功
    """
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file'}), 400
    
    file = request.files['audio']
    instruction = request.form.get('instruction')
    
    filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    try:
        result = process_audio_s2t(filepath, instruction)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/s2s', methods=['POST'])
def api_s2s():
    """语音对话 (语音转语音)
    ---
    tags: [Audio Processing]
    consumes: [multipart/form-data]
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
        description: 音频文件
      - name: max_tokens
        in: formData
        type: integer
        default: 2048
        description: 最大生成token数
    responses:
      200:
        description: 处理成功
    """
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file'}), 400
    
    file = request.files['audio']
    max_tokens = int(request.form.get('max_tokens', 2048))
    
    filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    output_path = os.path.join(OUTPUT_FOLDER, f"output_{uuid.uuid4()}.wav")
    file.save(filepath)
    
    try:
        result = process_audio_s2s(filepath, output_path, max_tokens)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/function_call', methods=['POST'])
def api_function_call():
    """语音函数调用
    ---
    tags: [Audio Processing]
    consumes: [multipart/form-data]
    parameters:
      - name: audio
        in: formData
        type: file
        required: true
      - name: tools
        in: formData
        type: string
        required: true
        description: JSON格式的工具定义
    responses:
      200:
        description: 函数调用结果
    """
    if 'audio' not in request.files:
        return jsonify({'error': 'No audio file'}), 400
    
    file = request.files['audio']
    tools_str = request.form.get('tools', '[]')
    
    try:
        tools = json.loads(tools_str)
    except:
        return jsonify({'error': 'Invalid tools JSON'}), 400
    
    filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    
    try:
        result = process_audio_s2t(filepath, tools=tools)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        if os.path.exists(filepath):
            os.remove(filepath)


@app.route('/api/output/<filename>')
def get_output(filename):
    """获取生成的音频文件"""
    return send_from_directory(OUTPUT_FOLDER, filename)


# ============= UI Routes =============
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
        .tab { padding: 12px 24px; background: var(--accent); border: none; color: var(--text); border-radius: 8px; cursor: pointer; }
        .tab.active { background: var(--primary); }
        .form-group { margin: 16px 0; }
        label { display: block; margin-bottom: 8px; font-weight: 500; }
        input, select, textarea { width: 100%; padding: 12px; border: 1px solid var(--accent); border-radius: 8px; background: var(--bg); color: var(--text); }
        button { padding: 12px 24px; background: var(--primary); border: none; color: white; border-radius: 8px; cursor: pointer; font-size: 16px; }
        button:hover { opacity: 0.9; }
        button:disabled { opacity: 0.5; cursor: not-allowed; }
        .result { background: var(--bg); padding: 16px; border-radius: 8px; margin-top: 16px; white-space: pre-wrap; }
        .status { display: flex; justify-content: space-between; align-items: center; padding: 12px; background: var(--accent); border-radius: 8px; margin-bottom: 16px; }
        .progress { height: 4px; background: var(--accent); border-radius: 2px; overflow: hidden; margin-top: 8px; }
        .progress-bar { height: 100%; background: var(--primary); width: 0; transition: width 0.3s; }
        .hidden { display: none; }
        audio { width: 100%; margin-top: 12px; }
        .lang-select { position: absolute; top: 20px; right: 20px; }
    </style>
</head>
<body>
    <select class="lang-select" id="langSelect" onchange="changeLang(this.value)">
        <option value="zh-CN">简体中文</option>
        <option value="en">English</option>
        <option value="ja">日本語</option>
    </select>
    <div class="container">
        <h1>🎙️ Fun-Audio-Chat</h1>
        <div class="status">
            <span id="gpuStatus">GPU: 检测中...</span>
            <button onclick="offloadGPU()" id="offloadBtn">释放显存</button>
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
        const i18n = {
            'zh-CN': { s2t: '语音转文本', s2s: '语音对话', fc: '函数调用', process: '开始处理', upload: '上传音频文件' },
            'en': { s2t: 'Speech to Text', s2s: 'Speech to Speech', fc: 'Function Call', process: 'Process', upload: 'Upload Audio' },
            'ja': { s2t: '音声からテキスト', s2s: '音声対話', fc: '関数呼び出し', process: '処理開始', upload: 'オーディオをアップロード' }
        };
        function changeLang(lang) { localStorage.setItem('lang', lang); }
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
            fd.append('instruction', document.getElementById('s2tInstruction').value);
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

@app.route('/')
def index():
    """Web UI首页"""
    return UI_HTML


# ============= Main Entry =============
if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--host', default='0.0.0.0')
    parser.add_argument('--port', type=int, default=8000)
    args = parser.parse_args()
    
    print(f"Starting Fun-Audio-Chat on http://{args.host}:{args.port}")
    print(f"API Docs: http://{args.host}:{args.port}/docs")
    
    app.run(host=args.host, port=args.port, threaded=True)
