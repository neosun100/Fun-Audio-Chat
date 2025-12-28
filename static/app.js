// Fun-Audio-Chat Modern UI - JavaScript
let currentMode = 's2t';
let selectedFile = null;
let stats = { processing: 0, waiting: 0, completed: 0, totalTime: 0 };

const DEFAULT_PROMPTS = {
    s2t: 'You are asked to generate text tokens.',
    s2s: 'You are asked to generate both text and speech tokens at the same time.',
    fc: 'You are asked to generate text tokens.',
    asr: 'You are asked to generate text tokens.',
    understand: 'You are asked to generate text tokens.',
    translate: 'You are asked to generate text tokens.',
    summarize: 'You are asked to generate text tokens.'
};

// Mode-specific instructions
const MODE_INSTRUCTIONS = {
    asr: 'Please help me transcribe the audio accurately.',
    understand: '', // Will use question input
    translate: '', // Will use target language
    summarize: 'Please summarize the content of this audio briefly and concisely.'
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    // Initialize language from localStorage
    const savedLang = localStorage.getItem('lang') || 'en';
    switchLanguage(savedLang);
    
    checkGPUStatus();
    setInterval(checkGPUStatus, 10000);
    setupDragDrop();
    resetPrompt();
});

// Toggle section visibility
function toggleSection(sectionId) {
    const section = document.getElementById(sectionId);
    const icon = document.getElementById(sectionId + 'Icon');
    
    if (section.classList.contains('collapsed')) {
        section.classList.remove('collapsed');
        icon.textContent = '▼';
    } else {
        section.classList.add('collapsed');
        icon.textContent = '▶';
    }
}

// Reset prompt to default
function resetPrompt() {
    document.getElementById('systemPrompt').value = DEFAULT_PROMPTS[currentMode];
}

// GPU Status
async function checkGPUStatus() {
    try {
        const res = await fetch('/api/gpu/status');
        const data = await res.json();
        
        document.getElementById('modelStatus').textContent = data.model_loaded ? 'Fun-Audio-Chat 8B' : t('notLoaded');
        document.getElementById('modelStatus').className = 'status-value' + (data.model_loaded ? ' loaded' : '');
        
        if (data.gpu) {
            document.getElementById('gpuName').textContent = data.gpu.device || '-';
            document.getElementById('vramUsed').textContent = data.gpu.memory_allocated || '-';
            document.getElementById('vramTotal').textContent = data.gpu.memory_reserved || '-';
        }
    } catch (e) {
        document.getElementById('modelStatus').textContent = t('connectionError');
    }
}

async function offloadGPU() {
    const btn = document.getElementById('unloadBtn');
    btn.disabled = true;
    btn.textContent = t('unloading');
    
    try {
        await fetch('/api/gpu/offload', { method: 'POST' });
        await checkGPUStatus();
    } catch (e) {
        console.error('Offload failed:', e);
    }
    
    btn.disabled = false;
    btn.textContent = t('unload');
}

// Mode Switching
function switchMode(mode) {
    currentMode = mode;
    
    document.querySelectorAll('.mode-tab').forEach(tab => {
        tab.classList.toggle('active', tab.dataset.mode === mode);
    });
    
    // Hide all mode-specific sections
    const sections = ['s2tSection', 's2sSection', 'fcSection', 'translateSection', 'understandSection'];
    sections.forEach(id => {
        const el = document.getElementById(id);
        if (el) el.classList.add('hidden');
    });
    
    // Show relevant section
    switch (mode) {
        case 's2t':
            document.getElementById('s2tSection').classList.remove('hidden');
            break;
        case 's2s':
            document.getElementById('s2sSection').classList.remove('hidden');
            break;
        case 'fc':
            document.getElementById('fcSection').classList.remove('hidden');
            break;
        case 'translate':
            document.getElementById('translateSection').classList.remove('hidden');
            break;
        case 'understand':
            document.getElementById('understandSection').classList.remove('hidden');
            break;
        // asr and summarize don't need extra options
    }
    
    // Update default prompt for mode
    resetPrompt();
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
        alert(t('selectAudioFile'));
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

// Get generation parameters from UI
function getGenerationParams() {
    return {
        max_tokens: parseInt(document.getElementById('maxTokens').value) || 512,
        temperature: parseFloat(document.getElementById('temperature').value) || 0.8,
        top_p: parseFloat(document.getElementById('topP').value) || 0.9,
        repetition_penalty: parseFloat(document.getElementById('repetitionPenalty').value) || 1.2,
        system_prompt: document.getElementById('systemPrompt').value
    };
}

// Process Audio
async function processAudio() {
    if (!selectedFile) {
        alert(t('selectAudioFirst'));
        return;
    }
    
    const btn = document.getElementById('processBtn');
    const progress = document.getElementById('progressContainer');
    const progressFill = document.getElementById('progressFill');
    const progressText = document.getElementById('progressText');
    const resultCard = document.getElementById('resultCard');
    const timingInfo = document.getElementById('timingInfo');
    
    btn.disabled = true;
    progress.classList.remove('hidden');
    resultCard.classList.add('hidden');
    timingInfo.classList.add('hidden');
    
    stats.processing++;
    updateStats();
    
    const startTime = Date.now();
    const params = getGenerationParams();
    
    let endpoint, formData = new FormData();
    formData.append('audio', selectedFile);
    formData.append('max_tokens', params.max_tokens);
    formData.append('temperature', params.temperature);
    formData.append('top_p', params.top_p);
    formData.append('repetition_penalty', params.repetition_penalty);
    formData.append('system_prompt', params.system_prompt);
    
    // Determine endpoint and instruction based on mode
    switch (currentMode) {
        case 's2t':
            endpoint = '/api/s2t';
            const instruction = document.getElementById('instruction').value;
            if (instruction) formData.append('instruction', instruction);
            break;
        case 's2s':
            endpoint = '/api/s2s';
            const generateAudio = document.getElementById('generateAudio').checked;
            formData.append('generate_audio', generateAudio);
            break;
        case 'fc':
            endpoint = '/api/function_call';
            formData.append('tools', document.getElementById('toolsDef').value);
            break;
        case 'asr':
            endpoint = '/api/s2t';
            formData.append('instruction', MODE_INSTRUCTIONS.asr);
            break;
        case 'understand':
            endpoint = '/api/s2t';
            const question = document.getElementById('question').value || 'What is the main content of this audio?';
            formData.append('instruction', question);
            break;
        case 'translate':
            endpoint = '/api/s2t';
            const targetLang = document.getElementById('targetLang').value;
            formData.append('instruction', `Please translate the content of this audio to ${targetLang}.`);
            break;
        case 'summarize':
            endpoint = '/api/s2t';
            formData.append('instruction', MODE_INSTRUCTIONS.summarize);
            break;
    }
    
    // Simulate progress
    let prog = 0;
    const progressInterval = setInterval(() => {
        prog = Math.min(prog + Math.random() * 10, 90);
        progressFill.style.width = prog + '%';
        progressText.textContent = t('processingProgress') + ' ' + Math.round(prog) + '%';
    }, 500);
    
    try {
        const res = await fetch(endpoint, { method: 'POST', body: formData });
        const data = await res.json();
        
        clearInterval(progressInterval);
        progressFill.style.width = '100%';
        progressText.textContent = t('complete');
        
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
                document.getElementById('resultContent').textContent = t('error') + ': ' + (data.error || data.detail);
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
            
            // Show timing info if available
            if (data.timings) {
                showTimingInfo(data.timings);
            }
        }, 500);
        
    } catch (e) {
        clearInterval(progressInterval);
        stats.processing--;
        updateStats();
        
        progress.classList.add('hidden');
        resultCard.classList.remove('hidden');
        document.getElementById('resultContent').textContent = t('error') + ': ' + e.message;
    }
    
    btn.disabled = false;
}

// Display timing information
function showTimingInfo(timings) {
    const timingInfo = document.getElementById('timingInfo');
    const timingGrid = document.getElementById('timingGrid');
    
    const items = [
        { label: t('audio'), value: (timings.audio_duration || 0).toFixed(1) + 's' },
        { label: t('preprocess'), value: (timings.preprocess || 0).toFixed(2) + 's' },
        { label: t('generate'), value: (timings.generate || 0).toFixed(1) + 's' },
        { label: t('total'), value: (timings.total || 0).toFixed(1) + 's' },
        { label: t('inputTokens'), value: timings.input_tokens || '-' },
        { label: t('outputTokens'), value: timings.output_tokens || '-' },
    ];
    
    if (timings.tts_synthesis) {
        items.push({ label: t('tts'), value: timings.tts_synthesis.toFixed(1) + 's' });
    }
    
    // Calculate speed
    if (timings.output_tokens && timings.generate) {
        const speed = (timings.output_tokens / timings.generate).toFixed(1);
        items.push({ label: t('speed'), value: speed + ' tok/s' });
    }
    
    timingGrid.innerHTML = items.map(item => `
        <div class="timing-item">
            <div class="timing-value">${item.value}</div>
            <div class="timing-label">${item.label}</div>
        </div>
    `).join('');
    
    timingInfo.classList.remove('hidden');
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
        btn.textContent = '✓ ' + t('copied');
        setTimeout(() => btn.textContent = '📋 ' + t('copy'), 2000);
    });
}
