// Fun-Audio-Chat i18n - Internationalization
const i18n = {
    en: {
        // Header
        title: 'Fun-Audio-Chat',
        subtitle: 'AI-Powered Large Audio Language Model for Natural Voice Interactions',
        
        // GPU Status
        currentModel: 'Current Model',
        notLoaded: 'Not Loaded',
        gpu: 'GPU',
        vramUsed: 'VRAM Used',
        vramTotal: 'VRAM Total',
        unload: 'Unload',
        unloading: 'Unloading...',
        
        // Stats
        processing: 'Processing',
        waiting: 'Waiting',
        completed: 'Completed',
        avgTime: 'Avg Time',
        
        // Mode
        selectMode: 'Select Mode',
        coreMode: 'Core',
        extendedMode: 'Extended',
        speechToText: 'Speech to Text',
        speechToSpeech: 'Speech to Speech',
        functionCalling: 'Function Calling',
        asrTranscribe: 'ASR Transcribe',
        audioUnderstanding: 'Audio Understanding',
        translate: 'Translate',
        summarize: 'Summarize',
        
        // Upload
        dropAudio: 'Drop audio file here or click to upload',
        supportedFormats: 'Supports WAV, MP3, FLAC, M4A',
        
        // Generation Settings
        generationSettings: 'Generation Settings',
        maxTokens: 'Max Tokens',
        maxTokensHint: 'Controls output length (64-4096)',
        temperature: 'Temperature',
        temperatureHint: 'Creativity (0=deterministic, 2=random)',
        topP: 'Top P',
        topPHint: 'Nucleus sampling (0.1-1.0)',
        repetitionPenalty: 'Repetition Penalty',
        repetitionPenaltyHint: 'Avoid repetition (1.0-2.0)',
        
        // System Prompt
        systemPrompt: 'System Prompt',
        reset: 'Reset',
        systemPromptHint: 'Defines model behavior',
        defaultPromptS2T: 'You are asked to generate text tokens.',
        defaultPromptS2S: 'You are asked to generate both text and speech tokens at the same time.',
        
        // Extended Mode Options
        translateOptions: 'Translate Options',
        targetLanguage: 'Target Language',
        targetLanguageHint: 'Select target language for translation',
        understandingOptions: 'Understanding Options',
        questionAboutAudio: 'Question about the audio',
        questionHint: 'Ask a specific question about the audio content',
        questionPlaceholder: 'e.g., What is the main topic? What emotion is expressed?',
        
        // S2T Options
        s2tOptions: 'S2T Options',
        additionalInstruction: 'Additional Instruction (Optional)',
        instructionPlaceholder: 'e.g., Summarize briefly, Translate to Chinese, Answer in 50 words...',
        instructionHint: 'Add specific instructions to control output',
        
        // S2T Options
        s2tOptions: 'S2T Options',
        
        // S2S Options
        s2sOptions: 'S2S Options',
        generateAudio: 'Generate Audio',
        generateAudioHint: 'Enable TTS synthesis (slower but produces audio)',
        
        // FC Options
        fcOptions: 'Function Calling Options',
        toolDefinitions: 'Tool Definitions (JSON)',
        toolDefinitionsHint: 'Define available tools in OpenAI function format',
        
        // Process
        processAudio: 'Process Audio',
        processingProgress: 'Processing...',
        complete: 'Complete!',
        
        // Result
        result: 'Result',
        copy: 'Copy',
        copied: 'Copied!',
        performance: 'Performance',
        audio: 'Audio',
        preprocess: 'Preprocess',
        generate: 'Generate',
        total: 'Total',
        inputTokens: 'Input Tokens',
        outputTokens: 'Output Tokens',
        tts: 'TTS',
        speed: 'Speed',
        
        // Footer
        poweredBy: 'Powered by Fun-Audio-Chat 8B',
        apiDocs: 'API Docs',
        
        // Errors
        selectAudioFirst: 'Please select an audio file first',
        selectAudioFile: 'Please select an audio file',
        connectionError: 'Connection Error',
        error: 'Error'
    },
    zh: {
        // Header
        title: 'Fun-Audio-Chat',
        subtitle: 'AI驱动的大型音频语言模型，实现自然语音交互',
        
        // GPU Status
        currentModel: '当前模型',
        notLoaded: '未加载',
        gpu: 'GPU',
        vramUsed: '显存使用',
        vramTotal: '显存预留',
        unload: '卸载',
        unloading: '卸载中...',
        
        // Stats
        processing: '处理中',
        waiting: '等待中',
        completed: '已完成',
        avgTime: '平均耗时',
        
        // Mode
        selectMode: '选择模式',
        coreMode: '核心',
        extendedMode: '扩展',
        speechToText: '语音转文本',
        speechToSpeech: '语音对话',
        functionCalling: '函数调用',
        asrTranscribe: 'ASR转录',
        audioUnderstanding: '音频理解',
        translate: '翻译',
        summarize: '摘要',
        
        // Upload
        dropAudio: '拖拽音频文件到此处或点击上传',
        supportedFormats: '支持 WAV, MP3, FLAC, M4A 格式',
        
        // Generation Settings
        generationSettings: '生成参数设置',
        maxTokens: '最大Token数',
        maxTokensHint: '控制输出长度 (64-4096)',
        temperature: '温度',
        temperatureHint: '创造性 (0=确定性, 2=随机)',
        topP: 'Top P',
        topPHint: '核采样 (0.1-1.0)',
        repetitionPenalty: '重复惩罚',
        repetitionPenaltyHint: '避免重复 (1.0-2.0)',
        
        // System Prompt
        systemPrompt: '系统提示词',
        reset: '重置',
        systemPromptHint: '定义模型行为',
        defaultPromptS2T: 'You are asked to generate text tokens.',
        defaultPromptS2S: 'You are asked to generate both text and speech tokens at the same time.',
        
        // Extended Mode Options
        translateOptions: '翻译选项',
        targetLanguage: '目标语言',
        targetLanguageHint: '选择翻译的目标语言',
        understandingOptions: '理解选项',
        questionAboutAudio: '关于音频的问题',
        questionHint: '针对音频内容提出具体问题',
        questionPlaceholder: '例如：主要话题是什么？表达了什么情感？',
        
        // S2T Options
        s2tOptions: '语音转文本选项',
        additionalInstruction: '附加指令 (可选)',
        instructionPlaceholder: '例如：简要总结、翻译成英文、用50字回答...',
        instructionHint: '添加特定指令以控制输出',
        
        // S2S Options
        s2sOptions: '语音对话选项',
        generateAudio: '生成语音',
        generateAudioHint: '启用语音合成 (较慢但会生成音频)',
        
        // FC Options
        fcOptions: '函数调用选项',
        toolDefinitions: '工具定义 (JSON)',
        toolDefinitionsHint: '使用 OpenAI 函数格式定义可用工具',
        
        // Process
        processAudio: '处理音频',
        processingProgress: '处理中...',
        complete: '完成！',
        
        // Result
        result: '结果',
        copy: '复制',
        copied: '已复制！',
        performance: '性能统计',
        audio: '音频',
        preprocess: '预处理',
        generate: '生成',
        total: '总计',
        inputTokens: '输入Token',
        outputTokens: '输出Token',
        tts: 'TTS合成',
        speed: '速度',
        
        // Footer
        poweredBy: '由 Fun-Audio-Chat 8B 驱动',
        apiDocs: 'API文档',
        
        // Errors
        selectAudioFirst: '请先选择音频文件',
        selectAudioFile: '请选择音频文件',
        connectionError: '连接错误',
        error: '错误'
    }
};

// Current language
let currentLang = localStorage.getItem('lang') || 'en';

// Get translation
function t(key) {
    return i18n[currentLang][key] || i18n['en'][key] || key;
}

// Switch language
function switchLanguage(lang) {
    currentLang = lang;
    localStorage.setItem('lang', lang);
    updateUI();
    
    // Update language buttons
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.lang === lang);
    });
}

// Update all UI text
function updateUI() {
    // Header
    document.querySelector('.title').textContent = t('title');
    document.querySelector('.subtitle').textContent = t('subtitle');
    
    // GPU Status
    document.querySelector('.status-label').textContent = t('currentModel');
    const modelStatus = document.getElementById('modelStatus');
    if (modelStatus.textContent === 'Not Loaded' || modelStatus.textContent === '未加载') {
        modelStatus.textContent = t('notLoaded');
    }
    
    // Metric labels
    const metricLabels = document.querySelectorAll('.metric-label');
    if (metricLabels.length >= 3) {
        metricLabels[0].textContent = t('gpu');
        metricLabels[1].textContent = t('vramUsed');
        metricLabels[2].textContent = t('vramTotal');
    }
    
    const unloadBtn = document.getElementById('unloadBtn');
    if (unloadBtn.textContent !== t('unloading')) {
        unloadBtn.textContent = t('unload');
    }
    
    // Stats
    const statLabels = document.querySelectorAll('.stat-label');
    if (statLabels.length >= 4) {
        statLabels[0].textContent = t('processing');
        statLabels[1].textContent = t('waiting');
        statLabels[2].textContent = t('completed');
        statLabels[3].textContent = t('avgTime');
    }
    
    // Mode group labels
    const modeGroupLabels = document.querySelectorAll('.mode-group-label');
    if (modeGroupLabels.length >= 2) {
        modeGroupLabels[0].textContent = t('coreMode');
        modeGroupLabels[1].textContent = t('extendedMode');
    }
    
    // Mode tabs - update each button's text span
    document.querySelector('.mode-title').textContent = t('selectMode');
    const modeButtons = document.querySelectorAll('.mode-tab');
    modeButtons.forEach(btn => {
        const mode = btn.dataset.mode;
        const textSpan = btn.querySelector('span:last-child');
        if (!textSpan) return;
        
        switch(mode) {
            case 's2t': textSpan.textContent = t('speechToText'); break;
            case 's2s': textSpan.textContent = t('speechToSpeech'); break;
            case 'fc': textSpan.textContent = t('functionCalling'); break;
            case 'asr': textSpan.textContent = t('asrTranscribe'); break;
            case 'understand': textSpan.textContent = t('audioUnderstanding'); break;
            case 'translate': textSpan.textContent = t('translate'); break;
            case 'summarize': textSpan.textContent = t('summarize'); break;
        }
    });
    
    // Upload
    document.querySelector('.upload-text').textContent = t('dropAudio');
    document.querySelector('.upload-hint').textContent = t('supportedFormats');
    
    // Generation Settings
    document.querySelectorAll('.section-header span:first-child').forEach((el, i) => {
        if (i === 0) el.innerHTML = '⚙️ ' + t('generationSettings');
        if (i === 1) el.innerHTML = '📝 ' + t('systemPrompt');
    });
    
    // Option labels and hints
    updateOptionLabels();
    
    // Process button
    document.querySelector('#processBtn span:last-child').textContent = t('processAudio');
    
    // Result
    document.querySelector('.result-title').textContent = t('result');
    document.querySelector('.btn-copy').textContent = '📋 ' + t('copy');
    document.querySelector('.timing-header').textContent = '⏱️ ' + t('performance');
    
    // Footer
    document.querySelector('.footer span:first-child').textContent = t('poweredBy');
    document.querySelector('.footer-links a:first-child').textContent = t('apiDocs');
}

function updateOptionLabels() {
    // Generation settings labels
    const labels = document.querySelectorAll('.option-label');
    const hints = document.querySelectorAll('.option-hint');
    
    labels.forEach(label => {
        const forId = label.getAttribute('for') || label.nextElementSibling?.id;
        switch (forId) {
            case 'maxTokens':
                label.textContent = t('maxTokens');
                break;
            case 'temperature':
                label.textContent = t('temperature');
                break;
            case 'topP':
                label.textContent = t('topP');
                break;
            case 'repetitionPenalty':
                label.textContent = t('repetitionPenalty');
                break;
            case 'instruction':
                label.textContent = t('additionalInstruction');
                break;
            case 'toolsDef':
                label.textContent = t('toolDefinitions');
                break;
        }
        
        // System prompt label with reset button
        if (label.textContent.includes('System Prompt') || label.textContent.includes('系统提示词')) {
            label.innerHTML = t('systemPrompt') + ' <button class="btn-reset" onclick="resetPrompt()">' + t('reset') + '</button>';
        }
        if (label.textContent.includes('Generate Audio') || label.textContent.includes('生成语音')) {
            label.textContent = t('generateAudio');
        }
        if (forId === 'targetLang') {
            label.textContent = t('targetLanguage');
        }
        if (forId === 'question') {
            label.textContent = t('questionAboutAudio');
        }
    });
    
    // Update hints
    hints.forEach(hint => {
        const input = hint.previousElementSibling;
        if (!input) return;
        
        switch (input.id) {
            case 'maxTokens':
                hint.textContent = t('maxTokensHint');
                break;
            case 'temperature':
                hint.textContent = t('temperatureHint');
                break;
            case 'topP':
                hint.textContent = t('topPHint');
                break;
            case 'repetitionPenalty':
                hint.textContent = t('repetitionPenaltyHint');
                break;
            case 'systemPrompt':
                hint.textContent = t('systemPromptHint');
                break;
            case 'instruction':
                hint.textContent = t('instructionHint');
                break;
            case 'toolsDef':
                hint.textContent = t('toolDefinitionsHint');
                break;
            case 'targetLang':
                hint.textContent = t('targetLanguageHint');
                break;
            case 'question':
                hint.textContent = t('questionHint');
                break;
        }
        
        // Handle hints after toggle switch
        if (hint.previousElementSibling?.classList?.contains('toggle-switch')) {
            hint.textContent = t('generateAudioHint');
        }
    });
    
    // Update placeholders
    const instruction = document.getElementById('instruction');
    if (instruction) instruction.placeholder = t('instructionPlaceholder');
    
    const question = document.getElementById('question');
    if (question) question.placeholder = t('questionPlaceholder');
    
    // Update section headers for mode-specific options
    const s2tHeader = document.querySelector('#s2tSection .section-header span:first-child');
    const s2sHeader = document.querySelector('#s2sSection .section-header span:first-child');
    const fcHeader = document.querySelector('#fcSection .section-header span:first-child');
    const translateHeader = document.querySelector('#translateSection .section-header span:first-child');
    const understandHeader = document.querySelector('#understandSection .section-header span:first-child');
    
    if (s2tHeader) s2tHeader.innerHTML = '📝 ' + t('s2tOptions');
    if (s2sHeader) s2sHeader.innerHTML = '🗣️ ' + t('s2sOptions');
    if (fcHeader) fcHeader.innerHTML = '⚡ ' + t('fcOptions');
    if (translateHeader) translateHeader.innerHTML = '🌐 ' + t('translateOptions');
    if (understandHeader) understandHeader.innerHTML = '🧠 ' + t('understandingOptions');
}

// Export for use in app.js
window.i18n = { t, switchLanguage, currentLang: () => currentLang };
