// Fun-Audio-Chat Modern UI - JavaScript
let currentMode = 's2t';
let selectedFile = null;
let stats = { processing: 0, waiting: 0, completed: 0, totalTime: 0 };

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkGPUStatus();
    setInterval(checkGPUStatus, 10000);
    setupDragDrop();
});

// GPU Status
async function checkGPUStatus() {
    try {
        const res = await fetch('/api/gpu/status');
        const data = await res.json();
        
        document.getElementById('modelStatus').textContent = data.model_loaded ? 'Fun-Audio-Chat 8B' : 'Not Loaded';
        document.getElementById('modelStatus').className = 'status-value' + (data.model_loaded ? ' loaded' : '');
        
        if (data.gpu) {
            document.getElementById('gpuName').textContent = data.gpu.device || '-';
            document.getElementById('vramUsed').textContent = data.gpu.memory_allocated || '-';
            document.getElementById('vramTotal').textContent = data.gpu.memory_reserved || '-';
        }
    } catch (e) {
        document.getElementById('modelStatus').textContent = 'Connection Error';
    }
}

async function offloadGPU() {
    const btn = document.getElementById('unloadBtn');
    btn.disabled = true;
    btn.textContent = 'Unloading...';
    
    try {
        await fetch('/api/gpu/offload', { method: 'POST' });
        await checkGPUStatus();
    } catch (e) {
        console.error('Offload failed:', e);
    }
    
    btn.disabled = false;
    btn.textContent = 'Unload';
}

// Mode Switching
function switchMode(mode) {
    currentMode = mode;
    
    document.querySelectorAll('.mode-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.mode === mode);
    });
    
    document.getElementById('s2tOptions').classList.toggle('hidden', mode !== 's2t');
    document.getElementById('s2sOptions').classList.toggle('hidden', mode !== 's2s');
    document.getElementById('fcOptions').classList.toggle('hidden', mode !== 'fc');
}

// File Handling
function setupDragDrop() {
    const zone = document.getElementById('uploadZone');
    
    ['dragenter', 'dragover', 'dragleave', 'drop'].forEach(event => {
        zone.addEventListener(event, e => {
            e.preventDefault();
            e.stopPropagation();
        });
    });
    
    ['dragenter', 'dragover'].forEach(event => {
        zone.addEventListener(event, () => zone.classList.add('dragover'));
    });
    
    ['dragleave', 'drop'].forEach(event => {
        zone.addEventListener(event, () => zone.classList.remove('dragover'));
    });
    
    zone.addEventListener('drop', e => {
        const files = e.dataTransfer.files;
        if (files.length > 0) {
            handleFile(files[0]);
        }
    });
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) handleFile(file);
}

function handleFile(file) {
    if (!file.type.startsWith('audio/')) {
        alert('Please select an audio file');
        return;
    }
    
    selectedFile = file;
    document.getElementById('fileName').textContent = `${file.name} (${formatSize(file.size)})`;
    document.getElementById('fileInfo').classList.remove('hidden');
    document.getElementById('uploadZone').style.display = 'none';
}

function removeFile() {
    selectedFile = null;
    document.getElementById('audioInput').value = '';
    document.getElementById('fileInfo').classList.add('hidden');
    document.getElementById('uploadZone').style.display = 'block';
}

function formatSize(bytes) {
    if (bytes < 1024) return bytes + ' B';
    if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
    return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
}

// Process Audio
async function processAudio() {
    if (!selectedFile) {
        alert('Please select an audio file first');
        return;
    }
    
    const btn = document.getElementById('processBtn');
    const progress = document.getElementById('progressContainer');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultCard = document.getElementById('resultCard');
    
    btn.disabled = true;
    progress.classList.remove('hidden');
    resultCard.classList.add('hidden');
    
    stats.processing++;
    updateStats();
    
    const startTime = Date.now();
    let endpoint, formData = new FormData();
    formData.append('audio', selectedFile);
    
    switch (currentMode) {
        case 's2t':
            endpoint = '/api/s2t';
            const instruction = document.getElementById('instruction').value;
            if (instruction) formData.append('instruction', instruction);
            break;
        case 's2s':
            endpoint = '/api/s2s';
            formData.append('max_tokens', document.getElementById('maxTokens').value);
            break;
        case 'fc':
            endpoint = '/api/function_call';
            formData.append('tools', document.getElementById('toolsDef').value);
            break;
    }
    
    // Simulate progress
    let prog = 0;
    const progressInterval = setInterval(() => {
        prog = Math.min(prog + Math.random() * 15, 90);
        progressFill.style.width = prog + '%';
        progressText.textContent = `Processing... ${Math.round(prog)}%`;
    }, 500);
    
    try {
        const res = await fetch(endpoint, { method: 'POST', body: formData });
        const data = await res.json();
        
        clearInterval(progressInterval);
        progressFill.style.width = '100%';
        progressText.textContent = 'Complete!';
        
        const elapsed = ((Date.now() - startTime) / 1000).toFixed(1);
        stats.processing--;
        stats.completed++;
        stats.totalTime += parseFloat(elapsed);
        updateStats();
        
        // Show result
        setTimeout(() => {
            progress.classList.add('hidden');
            resultCard.classList.remove('hidden');
            
            if (data.error || data.detail) {
                document.getElementById('resultContent').textContent = `Error: ${data.error || data.detail}`;
            } else {
                document.getElementById('resultContent').textContent = data.text || JSON.stringify(data, null, 2);
            }
            
            // Show audio if available
            const audioEl = document.getElementById('resultAudio');
            if (data.audio_path) {
                const filename = data.audio_path.split('/').pop();
                audioEl.src = `/api/output/${filename}`;
                audioEl.classList.remove('hidden');
            } else {
                audioEl.classList.add('hidden');
            }
        }, 500);
        
    } catch (e) {
        clearInterval(progressInterval);
        stats.processing--;
        updateStats();
        
        progress.classList.add('hidden');
        resultCard.classList.remove('hidden');
        document.getElementById('resultContent').textContent = `Error: ${e.message}`;
    }
    
    btn.disabled = false;
}

function updateStats() {
    document.getElementById('processing').textContent = stats.processing;
    document.getElementById('waiting').textContent = stats.waiting;
    document.getElementById('completed').textContent = stats.completed;
    
    const avgTime = stats.completed > 0 ? (stats.totalTime / stats.completed).toFixed(0) : 0;
    document.getElementById('avgTime').textContent = avgTime + 's';
}

function copyResult() {
    const content = document.getElementById('resultContent').textContent;
    navigator.clipboard.writeText(content).then(() => {
        const btn = document.querySelector('.btn-copy');
        btn.textContent = '✓ Copied!';
        setTimeout(() => btn.textContent = '📋 Copy', 2000);
    });
}
