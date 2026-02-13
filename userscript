

    // ==UserScript==
    // @name         DOJ Epstein File Detector
    // @namespace    http://tampermonkey.net/
    // @version      1.2
    // @description  Automatically detect and find videos, archives, images mislabeled as PDFs on DOJ Epstein files page
    // @author       You
    // @match        https://www.justice.gov/epstein*
    // @grant        GM_download
    // @grant        GM_setClipboard
    // @run-at       document-end
    // ==/UserScript==
     
    (function () {
        'use strict';
     
        console.log('DOJ File Detector v1.2 (BFS Scan): Starting...');
     
        // Default Configuration
        const DEFAULT_CONFIG = {
     
            MAX_FILE_SIZE: 500 * 1024 * 1024,
            DELAY_MIN: 1000,
            DELAY_MAX: 2000,
            ENABLED_TYPES: {
                video: true,
                archive: false,
                image: false,
                audio: true,
                document: false
            },
            // Start empty, will populate
            ENABLED_EXTENSIONS: {}
        };
     
        let CONFIG = JSON.parse(JSON.stringify(DEFAULT_CONFIG));
     
        // Download state tracking
        let downloadStats = {
            found: 0,
            downloaded: 0,
            failed: 0
        };
     
        // File extensions to try
        const FILE_EXTENSIONS = {
            video: ['.mp4', '.mov', '.m4v', '.avi', '.wmv', '.flv', '.mkv', '.webm', '.mpg', '.mpeg', '.3gp'],
            archive: ['.zip', '.rar', '.7z', '.tar', '.gz'],
            image: ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.webp'],
            audio: ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.wma'],
            document: ['.doc', '.docx', '.xls', '.xlsx', '.ppt', '.pptx']
        };
     
        const ALL_EXTENSIONS = Object.values(FILE_EXTENSIONS).flat();
        const processedLinks = new Set();
        const resolvedLinks = new Set(); // Track links that have been successfully found
        const foundFiles = [];
     
        // Initialize Config with Extensions
        function initConfig() {
            // Ensure all extensions exist in config
            ALL_EXTENSIONS.forEach(ext => {
                if (CONFIG.ENABLED_EXTENSIONS[ext] === undefined) {
                    // Default to true
                    CONFIG.ENABLED_EXTENSIONS[ext] = true;
                }
            });
     
            loadConfig();
        }
     
        function loadConfig() {
            const saved = localStorage.getItem('doj_config');
            if (saved) {
                try {
                    const parsed = JSON.parse(saved);
                    // Merge saved config
                    CONFIG = { ...CONFIG, ...parsed };
                    // Ensure extensions object exists if old config
                    if (!CONFIG.ENABLED_EXTENSIONS) CONFIG.ENABLED_EXTENSIONS = {};
                    ALL_EXTENSIONS.forEach(ext => {
                        if (CONFIG.ENABLED_EXTENSIONS[ext] === undefined) CONFIG.ENABLED_EXTENSIONS[ext] = true;
                    });
                } catch (e) {
                    console.error('Failed to load config', e);
                }
            }
        }
     
        function saveConfig() {
            localStorage.setItem('doj_config', JSON.stringify(CONFIG));
            console.log('Config saved');
        }
     
        // Create modern styles
        const style = document.createElement('style');
        style.textContent = `
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
     
            #doj-file-detector {
                position: fixed;
                top: 20px;
                right: 20px;
                width: 360px;
                background: rgba(15, 15, 25, 0.95);
                backdrop-filter: blur(20px);
                -webkit-backdrop-filter: blur(20px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 20px;
                padding: 0;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
                z-index: 10000;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
                max-height: 90vh;
                overflow: hidden;
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
            }
     
            #doj-file-detector:hover {
                box-shadow: 0 30px 60px -12px rgba(0, 0, 0, 0.6);
                transform: translateY(-2px);
            }
     
            .doj-header {
                display: flex;
                align-items: center;
                gap: 12px;
                padding: 16px 20px;
                background: linear-gradient(135deg, rgba(124, 58, 237, 0.3), rgba(236, 72, 153, 0.2));
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }
     
            .doj-logo {
                width: 48px;
                height: 48px;
                border-radius: 12px;
                object-fit: cover;
                box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            }
     
            .doj-title-group {
                flex: 1;
            }
     
            .doj-title {
                font-size: 16px;
                font-weight: 700;
                color: #fff;
                margin: 0;
                letter-spacing: -0.3px;
            }
     
            .doj-subtitle {
                font-size: 11px;
                color: rgba(255, 255, 255, 0.6);
                margin-top: 2px;
            }
     
            .doj-icon-btn {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                width: 32px;
                height: 32px;
                border-radius: 8px;
                color: rgba(255, 255, 255, 0.6);
                font-size: 16px;
                cursor: pointer;
                transition: all 0.2s;
                display: flex;
                align-items: center;
                justify-content: center;
                margin-left: 4px;
            }
     
            .doj-icon-btn:hover {
                background: rgba(255, 255, 255, 0.2);
                color: #fff;
            }
     
            .doj-body {
                padding: 16px 20px;
                max-height: 450px;
                overflow-y: auto;
            }
     
            .doj-toggle {
                display: flex;
                align-items: center;
                justify-content: space-between;
                padding: 12px 16px;
                background: rgba(255, 255, 255, 0.05);
                border-radius: 12px;
                margin-bottom: 16px;
            }
     
            .doj-toggle.small {
                padding: 8px 12px;
                margin-bottom: 8px;
                background: rgba(255, 255, 255, 0.03);
            }
     
            .doj-toggle-label {
                font-size: 13px;
                color: rgba(255, 255, 255, 0.9);
                font-weight: 500;
                display: flex;
                flex-direction: column;
            }
     
             .doj-toggle-sub {
                font-size: 10px; 
                color: rgba(255,255,255,0.4); 
                margin-top: 2px;
                font-weight: normal;
            }
     
            .doj-switch {
                position: relative;
                width: 44px;
                height: 24px;
            }
     
            .doj-switch input {
                opacity: 0;
                width: 0;
                height: 0;
            }
     
            .doj-slider {
                position: absolute;
                cursor: pointer;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: rgba(255, 255, 255, 0.1);
                border-radius: 24px;
                transition: all 0.3s;
            }
     
            .doj-slider:before {
                position: absolute;
                content: "";
                height: 18px;
                width: 18px;
                left: 3px;
                bottom: 3px;
                background: #fff;
                border-radius: 50%;
                transition: all 0.3s;
            }
     
            .doj-switch input:checked + .doj-slider {
                background: linear-gradient(135deg, #8b5cf6, #ec4899);
            }
     
            .doj-switch input:checked + .doj-slider:before {
                transform: translateX(20px);
            }
     
            .doj-btn-group {
                display: flex;
                gap: 10px;
                margin-bottom: 16px;
            }
     
            .doj-btn {
                flex: 1;
                padding: 12px 16px;
                border: none;
                border-radius: 10px;
                font-size: 13px;
                font-weight: 600;
                cursor: pointer;
                transition: all 0.2s;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 6px;
            }
     
            .doj-btn-primary {
                background: linear-gradient(135deg, #8b5cf6, #7c3aed);
                color: #fff;
            }
     
            .doj-btn-primary:hover {
                background: linear-gradient(135deg, #9d74f7, #8b5cf6);
                transform: translateY(-1px);
                box-shadow: 0 4px 12px rgba(139, 92, 246, 0.4);
            }
     
            .doj-btn-secondary {
                background: rgba(255, 255, 255, 0.1);
                color: rgba(255, 255, 255, 0.9);
            }
     
            .doj-btn-secondary:hover {
                background: rgba(255, 255, 255, 0.15);
            }
     
            .doj-btn-success {
                background: linear-gradient(135deg, #10b981, #059669);
                color: #fff;
            }
     
            .doj-btn-success:hover {
                background: linear-gradient(135deg, #34d399, #10b981);
            }
     
            .doj-progress {
                background: rgba(255, 255, 255, 0.1);
                border-radius: 8px;
                height: 6px;
                overflow: hidden;
                margin-bottom: 8px;
            }
     
            .doj-progress-bar {
                height: 100%;
                background: linear-gradient(90deg, #8b5cf6, #ec4899);
                border-radius: 8px;
                transition: width 0.3s;
            }
     
            .doj-progress-text {
                font-size: 11px;
                color: rgba(255, 255, 255, 0.6);
                margin-bottom: 16px;
            }
     
            .doj-stats {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 8px;
                padding: 12px;
                background: rgba(255, 255, 255, 0.05);
                border-radius: 12px;
                margin-bottom: 16px;
            }
     
            .doj-stat {
                text-align: center;
            }
     
            .doj-stat-value {
                font-size: 20px;
                font-weight: 700;
                color: #fff;
            }
     
            .doj-stat-label {
                font-size: 10px;
                color: rgba(255, 255, 255, 0.5);
                text-transform: uppercase;
                letter-spacing: 0.5px;
            }
     
            .doj-file-list {
                max-height: 220px;
                overflow-y: auto;
            }
     
            .doj-file-item {
                display: flex;
                align-items: center;
                gap: 10px;
                padding: 10px 12px;
                background: rgba(255, 255, 255, 0.05);
                border-radius: 10px;
                margin-bottom: 8px;
                transition: all 0.2s;
            }
     
            .doj-file-item:hover {
                background: rgba(255, 255, 255, 0.08);
            }
     
            .doj-file-icon {
                width: 36px;
                height: 36px;
                border-radius: 8px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 16px;
                flex-shrink: 0;
            }
     
            .doj-file-icon.video { background: linear-gradient(135deg, #10b981, #059669); }
            .doj-file-icon.archive { background: linear-gradient(135deg, #f59e0b, #d97706); }
            .doj-file-icon.image { background: linear-gradient(135deg, #06b6d4, #0891b2); }
            .doj-file-icon.audio { background: linear-gradient(135deg, #f97316, #ea580c); }
            .doj-file-icon.document { background: linear-gradient(135deg, #ef4444, #dc2626); }
     
            .doj-file-info {
                flex: 1;
                min-width: 0;
            }
     
            .doj-file-name {
                font-size: 12px;
                font-weight: 500;
                color: #fff;
                white-space: nowrap;
                overflow: hidden;
                text-overflow: ellipsis;
            }
     
            .doj-file-size {
                font-size: 10px;
                color: rgba(255, 255, 255, 0.5);
            }
     
            .doj-file-dl {
                padding: 6px 10px;
                background: rgba(139, 92, 246, 0.3);
                border: none;
                border-radius: 6px;
                color: #fff;
                font-size: 11px;
                cursor: pointer;
                transition: all 0.2s;
            }
     
            .doj-file-dl:hover {
                background: rgba(139, 92, 246, 0.5);
            }
     
            .file-container {
                margin: 10px 0;
                border: 2px solid #8b5cf6;
                border-radius: 12px;
                padding: 16px;
                background: rgba(139, 92, 246, 0.1);
            }
     
     
            /* Player Modal Styles */
            #doj-media-modal, #doj-settings-modal {
                display: none;
                position: fixed;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                background: rgba(0, 0, 0, 0.85);
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                z-index: 20000;
                align-items: center;
                justify-content: center;
                opacity: 0;
                transition: opacity 0.3s ease;
            }
     
            #doj-media-modal.active, #doj-settings-modal.active {
                opacity: 1;
            }
     
            .doj-media-content, .doj-settings-content {
                position: relative;
                width: 90%;
                max-width: 1000px;
                max-height: 90vh;
                background: rgba(20, 20, 30, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                padding: 20px;
                box-shadow: 0 50px 100px -20px rgba(0, 0, 0, 0.7);
                display: flex;
                flex-direction: column;
                gap: 16px;
            }
     
            .doj-settings-content {
                 max-width: 500px;
            }
     
            .doj-media-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding-bottom: 16px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.1);
            }
     
            .doj-media-title {
                color: #fff;
                font-size: 16px;
                font-weight: 600;
                margin: 0;
            }
     
            .doj-media-close, .doj-settings-close {
                background: rgba(255, 255, 255, 0.1);
                border: none;
                width: 32px;
                height: 32px;
                border-radius: 8px;
                color: #fff;
                cursor: pointer;
                transition: all 0.2s;
                display: flex;
                align-items: center;
                justify-content: center;
            }
     
            .doj-media-close:hover, .doj-settings-close:hover {
                background: rgba(239, 68, 68, 0.2);
                color: #ef4444;
            }
     
            .doj-media-body {
                flex: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                min-height: 400px;
                background: #000;
                border-radius: 8px;
                overflow: hidden;
            }
     
            .doj-settings-body {
                flex: 1;
                overflow-y: auto;
                max-height: 60vh;
            }
     
            .doj-input-group {
                margin-bottom: 16px;
            }
     
            .doj-input-label {
                display: block;
                font-size: 12px;
                color: rgba(255, 255, 255, 0.7);
                margin-bottom: 6px;
            }
     
            .doj-input {
                width: 100%;
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.1);
                padding: 8px 12px;
                border-radius: 8px;
                color: #fff;
                font-family: inherit;
            }
     
            .doj-ext-grid {
                display: grid;
                grid-template-columns: repeat(3, 1fr);
                gap: 8px;
                margin-top: 8px;
                padding: 8px;
                background: rgba(255,255,255,0.02);
                border-radius: 8px;
            }
     
            .doj-ext-item {
                display: flex;
                align-items: center;
                gap: 6px;
                font-size: 11px;
                color: rgba(255,255,255,0.8);
                cursor: pointer;
            }
     
            .doj-media-body video,
            .doj-media-body audio,
            .doj-media-body img {
                max-width: 100%;
                max-height: 70vh;
                border-radius: 4px;
            }
     
            /* Inline Result Styles */
            .doj-inline-result {
                display: inline-flex;
                align-items: center;
                gap: 12px;
                padding: 8px 16px;
                margin: 8px 0 16px 0;
                background: linear-gradient(135deg, rgba(20, 20, 30, 0.95), rgba(30, 30, 45, 0.95));
                border: 1px solid rgba(139, 92, 246, 0.3);
                border-left: 4px solid #8b5cf6;
                border-radius: 8px;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                animation: slideDown 0.3s ease-out forwards;
                max-width: fit-content;
            }
     
            @keyframes slideDown {
                from { opacity: 0; transform: translateY(-10px); }
                to { opacity: 1; transform: translateY(0); }
            }
     
            .doj-inline-icon {
                font-size: 20px;
            }
     
            .doj-inline-info {
                display: flex;
                flex-direction: column;
            }
     
            .doj-inline-name {
                font-weight: 600;
                color: #fff;
                font-size: 13px;
            }
     
            .doj-inline-meta {
                font-size: 11px;
                color: rgba(255,255,255,0.6);
            }
     
            .doj-inline-actions {
                display: flex;
                gap: 8px;
                margin-left: 8px;
            }
        `;
        document.head.appendChild(style);
     
        // Helper for random delays
        const randomDelay = (min = 200, max = 500) => {
            const ms = Math.floor(Math.random() * (max - min) + min);
            return new Promise(resolve => setTimeout(resolve, ms));
        };
     
        // Create main interface
        function createMainInterface() {
            const container = document.createElement('div');
            container.id = 'doj-file-detector';
     
            container.innerHTML = `
                <div class="doj-header">
                    <div style="width: 48px; height: 48px; border-radius: 12px; background: linear-gradient(135deg, #8b5cf6, #ec4899); display: flex; align-items: center; justify-content: center; font-size: 24px;">📁</div>
                    <div class="doj-title-group">
                        <h3 class="doj-title">DOJ File Detector</h3>
                        <div class="doj-subtitle">Settings & Stealth v1.2</div>
                        <div style="font-size: 10px; color: rgba(255,255,255,0.5); margin-top: 4px;">
                            Target Search: <span style="color: #fff; background: rgba(255,255,255,0.1); padding: 1px 4px; border-radius: 3px; cursor: pointer; border: 1px solid rgba(255,255,255,0.1);" title="Click to copy" onclick="navigator.clipboard.writeText('No Images Produced'); this.style.borderColor='#10b981'; setTimeout(()=>this.style.borderColor='rgba(255,255,255,0.1)', 500);">No Images Produced</span>
                        </div>
                    </div>
                    <button class="doj-icon-btn" id="doj-settings-btn" title="Settings">⚙️</button>
                    <button class="doj-icon-btn" id="doj-close">×</button>
                </div>
     
                <div class="doj-body">
     
     
                    <div style="margin-bottom: 16px;">
                        <div style="font-size: 11px; color: rgba(255,255,255,0.5); margin-bottom: 8px; text-transform: uppercase; letter-spacing: 0.5px;">File Types to Scan</div>
                        <div id="doj-type-toggles"></div>
                    </div>
     
                    <div class="doj-btn-group">
                        <button class="doj-btn doj-btn-primary" id="doj-scan">
                            <span>🔍</span> Scan Page
                        </button>
                        <button class="doj-btn doj-btn-success" id="doj-download-all" style="display: none;">
                            <span>⬇️</span> Download All
                        </button>
                    </div>
     
                    <div id="doj-progress-container" style="display: none;">
                        <div class="doj-progress">
                            <div class="doj-progress-bar" id="doj-progress-bar" style="width: 0%"></div>
                        </div>
                        <div class="doj-progress-text" id="doj-progress-text">Scanning...</div>
                    </div>
     
                    <div class="doj-stats" id="doj-stats" style="display: none;">
                        <div class="doj-stat">
                            <div class="doj-stat-value" id="stat-found">0</div>
                            <div class="doj-stat-label">Found</div>
                        </div>
                        <div class="doj-stat">
                            <div class="doj-stat-value" id="stat-downloaded">0</div>
                            <div class="doj-stat-label">Downloaded</div>
                        </div>
                        <div class="doj-stat">
                            <div class="doj-stat-value" id="stat-failed">0</div>
                            <div class="doj-stat-label">Failed</div>
                        </div>
                    </div>
     
                    <div class="doj-file-list" id="doj-file-list"></div>
                </div>
            `;
     
            document.body.appendChild(container);
     
            // Event listeners
            document.getElementById('doj-close').onclick = () => {
                container.style.display = 'none';
            }
     
            document.getElementById('doj-settings-btn').onclick = () => {
                openSettingsModal();
            }
     
            document.getElementById('doj-scan').onclick = () => {
                scanCurrentPage();
            };
     
            document.getElementById('doj-download-all').onclick = () => {
                downloadAllFiles();
            };
     
     
     
     
     
            // Create type toggles
            const typeContainer = document.getElementById('doj-type-toggles');
            Object.keys(FILE_EXTENSIONS).forEach(type => {
                const div = document.createElement('div');
                div.className = 'doj-toggle small';
     
                // Format example extensions
                const examples = FILE_EXTENSIONS[type].slice(0, 3).join(', ') + (FILE_EXTENSIONS[type].length > 3 ? '...' : '');
     
                div.innerHTML = `
                    <span class="doj-toggle-label">
                        <div style="display:flex; align-items:center; gap:8px;">
                            <span>${getCategoryIcon(type)}</span> 
                            ${type.charAt(0).toUpperCase() + type.slice(1)}s
                        </div>
                        <div class="doj-toggle-sub">${examples}</div>
                    </span>
                    <label class="doj-switch" style="transform: scale(0.8);">
                        <input type="checkbox" data-type="${type}" ${CONFIG.ENABLED_TYPES[type] ? 'checked' : ''}>
                        <span class="doj-slider"></span>
                    </label>
                `;
     
                div.querySelector('input').onchange = (e) => {
                    CONFIG.ENABLED_TYPES[type] = e.target.checked;
                    saveConfig();
                };
     
                typeContainer.appendChild(div);
            });
     
            return container;
        }
     
        // Create Settings Modal
        function createSettingsModal() {
            const modal = document.createElement('div');
            modal.id = 'doj-settings-modal';
            modal.innerHTML = `
                <div class="doj-settings-content">
                    <div class="doj-media-header">
                        <h3 class="doj-media-title">⚙️ Advanced Settings</h3>
                        <button class="doj-settings-close" id="doj-settings-close">×</button>
                    </div>
                    <div class="doj-settings-body">
                        <div style="font-size:11px; text-transform:uppercase; color:rgba(255,255,255,0.4); margin-bottom:12px; font-weight:600;">Stealth Settings</div>
                        <div class="doj-input-group">
                            <label class="doj-input-label">Minimum Request Delay (ms)</label>
                            <input type="number" class="doj-input" id="doj-set-min" value="${CONFIG.DELAY_MIN}">
                        </div>
                        <div class="doj-input-group">
                            <label class="doj-input-label">Maximum Request Delay (ms)</label>
                            <input type="number" class="doj-input" id="doj-set-max" value="${CONFIG.DELAY_MAX}">
                        </div>
     
                        <div style="margin: 20px 0 12px 0; border-top: 1px solid rgba(255,255,255,0.1); padding-top: 20px;">
                            <div style="font-size:11px; text-transform:uppercase; color:rgba(255,255,255,0.4); margin-bottom:12px; font-weight:600;">Granular Extension Control</div>
                            <div id="doj-settings-exts"></div>
                        </div>
                    </div>
                    <div style="padding-top:16px; display:flex; gap:10px;">
                         <button class="doj-btn doj-btn-primary" id="doj-settings-save">Save Settings</button>
                    </div>
                </div>
             `;
            document.body.appendChild(modal);
     
            // Event listeners
            document.getElementById('doj-settings-close').onclick = () => {
                modal.classList.remove('active');
                setTimeout(() => modal.style.display = 'none', 300);
            }
     
            document.getElementById('doj-settings-save').onclick = () => {
                CONFIG.DELAY_MIN = parseInt(document.getElementById('doj-set-min').value) || 200;
                CONFIG.DELAY_MAX = parseInt(document.getElementById('doj-set-max').value) || 500;
                saveConfig();
                modal.classList.remove('active');
                setTimeout(() => modal.style.display = 'none', 300);
                alert('Settings Saved!');
            }
     
            return modal;
        }
     
        function openSettingsModal() {
            let modal = document.getElementById('doj-settings-modal');
            if (!modal) modal = createSettingsModal();
     
            // Populate Granular Extensions
            const container = document.getElementById('doj-settings-exts');
            container.innerHTML = '';
     
            Object.keys(FILE_EXTENSIONS).forEach(type => {
                const exts = FILE_EXTENSIONS[type];
                const group = document.createElement('div');
                group.style.marginBottom = '16px';
                group.innerHTML = `
                    <div style="display:flex; align-items:center; gap:8px; margin-bottom:4px; font-weight:600; font-size:12px; color:#fff;">
                        ${getCategoryIcon(type)} ${type.toUpperCase()}
                    </div>
                `;
                const grid = document.createElement('div');
                grid.className = 'doj-ext-grid';
     
                exts.forEach(ext => {
                    const label = document.createElement('label');
                    label.className = 'doj-ext-item';
                    const isChecked = CONFIG.ENABLED_EXTENSIONS[ext] !== false; // Default true
                    label.innerHTML = `
                        <input type="checkbox" style="accent-color:#8b5cf6;" ${isChecked ? 'checked' : ''}>
                        ${ext}
                     `;
                    label.querySelector('input').onchange = (e) => {
                        CONFIG.ENABLED_EXTENSIONS[ext] = e.target.checked;
                    };
                    grid.appendChild(label);
                });
     
                group.appendChild(grid);
                container.appendChild(group);
            });
     
            document.getElementById('doj-set-min').value = CONFIG.DELAY_MIN;
            document.getElementById('doj-set-max').value = CONFIG.DELAY_MAX;
     
            modal.style.display = 'flex';
            // force reflow
            modal.offsetHeight;
            modal.classList.add('active');
        }
     
        // Get file category
        function getFileCategory(extension) {
            for (const [category, extensions] of Object.entries(FILE_EXTENSIONS)) {
                if (extensions.includes(extension)) {
                    return category;
                }
            }
            return 'unknown';
        }
     
        // Get icon for category
        function getCategoryIcon(category) {
            const icons = {
                video: '🎬',
                archive: '📦',
                image: '🖼️',
                audio: '🎵',
                document: '📄'
            };
            return icons[category] || '📁';
        }
     
        // Download a single file
        function downloadFile(fileData) {
            const filename = fileData.url.split('/').pop();
     
            if (typeof GM_download !== 'undefined') {
                GM_download({
                    url: fileData.url,
                    name: filename,
                    onerror: function (err) {
                        console.error('Download failed:', err);
                        downloadStats.failed++;
                        updateStats();
                    },
                    onload: function () {
                        console.log('Downloaded:', filename);
                        downloadStats.downloaded++;
                        updateStats();
                    }
                });
            } else {
                // Fallback to regular download
                const a = document.createElement('a');
                a.href = fileData.url;
                a.download = filename;
                a.click();
                downloadStats.downloaded++;
                updateStats();
            }
        }
     
        // Download all found files
        function downloadAllFiles() {
            foundFiles.forEach((fileData, index) => {
                setTimeout(() => {
                    downloadFile(fileData);
                }, index * 1000); // 1 second delay between downloads
            });
        }
     
        // Update statistics display
        function updateStats() {
            const statsElement = document.getElementById('doj-stats');
            statsElement.style.display = 'grid';
     
            document.getElementById('stat-found').textContent = downloadStats.found;
            document.getElementById('stat-downloaded').textContent = downloadStats.downloaded;
            document.getElementById('stat-failed').textContent = downloadStats.failed;
     
            if (foundFiles.length > 0) {
                document.getElementById('doj-download-all').style.display = 'flex';
            }
        }
     
        // Fetch with retry logic (Stealth/Robustness)
        async function fetchWithRetry(url, retries = 3, delay = 1000) {
            try {
                const response = await fetch(url, { method: 'HEAD' });
     
                // Fail fast on certain status codes (Do not retry)
                if (response.status === 403 || response.status === 429 || response.status === 404) {
                    return response;
                }
     
                // If success, return response
                if (response.ok) {
                    return response;
                }
     
                // Check if 5xx error or other retryable status
                if (response.status >= 500 && retries > 0) {
                    console.warn(`Retrying ${url} (Status: ${response.status}). Retries left: ${retries}`);
                    await new Promise(resolve => setTimeout(resolve, delay));
                    return fetchWithRetry(url, retries - 1, delay * 2); // Exponential backoff
                }
     
                return response;
            } catch (error) {
                // Network error (e.g., DNS, offline)
                if (retries > 0) {
                    console.warn(`Retrying ${url} (Network Error). Retries left: ${retries}`);
                    await new Promise(resolve => setTimeout(resolve, delay));
                    return fetchWithRetry(url, retries - 1, delay * 2);
                }
                throw error; // Propagate if no retries left
            }
        }
     
        // Test if a URL is a valid file
        async function testFileUrl(pdfUrl, extension) {
            const fileUrl = pdfUrl.replace('.pdf', extension);
     
            try {
                // Use retry logic instead of direct fetch
                const response = await fetchWithRetry(fileUrl);
     
                // Rate Limit / Block Detection
                if (response.status === 403 || response.status === 429) {
                    return { success: false, reason: 'blocked', status: response.status };
                }
     
                if (response.ok) {
                    const contentLength = parseInt(response.headers.get('Content-Length') || '0');
                    const contentType = response.headers.get('Content-Type') || '';
                    const category = getFileCategory(extension);
     
                    if (contentLength > CONFIG.MAX_FILE_SIZE) {
                        return { success: false, reason: 'too_large' };
                    }
     
                    const minSize = ['video', 'archive'].includes(category) ? 100000 : 10000;
     
                    if (contentLength > minSize ||
                        contentType.includes('video') ||
                        contentType.includes('image') ||
                        contentType.includes('audio') ||
                        contentType.includes('application')) {
     
                        return {
                            success: true,
                            url: fileUrl,
                            size: contentLength,
                            type: contentType,
                            extension: extension,
                            category: category
                        };
                    }
                }
            } catch (error) {
                // Silently fail for HEAD requests
            }
     
            return { success: false };
        }
     
        // Update progress
        function updateProgress(current, total, status, details) {
            const progressContainer = document.getElementById('doj-progress-container');
            const progressBar = document.getElementById('doj-progress-bar');
            const progressText = document.getElementById('doj-progress-text');
     
            if (progressContainer) {
                progressContainer.style.display = 'block';
                const percent = (current / total) * 100;
                progressBar.style.width = `${percent}%`;
     
                let statusHtml = status;
                if (details) {
                    statusHtml += ` <span style="opacity: 0.7; font-size: 0.9em;">(${details})</span>`;
                }
                progressText.innerHTML = statusHtml;
            }
        }
     
        // Add file to results list
        function addFileToResults(fileData) {
            const fileList = document.getElementById('doj-file-list');
            const filename = fileData.url.split('/').pop();
     
            foundFiles.push(fileData);
            downloadStats.found++;
     
            if (fileList) {
                const fileItem = document.createElement('div');
                fileItem.className = 'doj-file-item';
                fileItem.innerHTML = `
                    <div class="doj-file-icon ${fileData.category}">${getCategoryIcon(fileData.category)}</div>
                    <div class="doj-file-info">
                        <div class="doj-file-name" title="${filename}">${filename}</div>
                        <div class="doj-file-size">${(fileData.size / 1024 / 1024).toFixed(1)} MB • ${fileData.category}</div>
                    </div>
                    ${['video', 'audio', 'image'].includes(fileData.category) ?
                        `<button class="doj-file-dl play-btn" style="background: linear-gradient(135deg, #10b981, #059669); margin-right: 5px;" title="Play/View">▶️</button>` :
                        ''}
                    <button class="doj-file-dl download-btn" title="Download">⬇️</button>
                `;
     
                // Add event listeners
                const playBtn = fileItem.querySelector('.play-btn');
                if (playBtn) {
                    playBtn.onclick = () => playMedia(fileData);
                }
     
                fileItem.querySelector('.download-btn').onclick = function () {
                    downloadFile(fileData);
                };
     
                fileList.appendChild(fileItem);
            }
     
            updateStats();
     
     
        }
     
        // Create Player Interface
        function createPlayerInterface() {
            const modal = document.createElement('div');
            modal.id = 'doj-media-modal';
            modal.innerHTML = `
                <div class="doj-media-content">
                    <div class="doj-media-header">
                        <h3 class="doj-media-title">Media Preview</h3>
                        <button class="doj-media-close" id="doj-player-close">×</button>
                    </div>
                    <div class="doj-media-body" id="doj-player-container">
                        <!-- Media Content Injected Here -->
                    </div>
                </div>
            `;
            document.body.appendChild(modal);
     
            // Close events
            const closeBtn = document.getElementById('doj-player-close');
            closeBtn.onclick = closePlayer;
            modal.onclick = (e) => {
                if (e.target === modal) closePlayer();
            };
     
            return modal;
        }
     
        // Play Media
        function playMedia(fileData) {
            const modal = document.getElementById('doj-media-modal') || createPlayerInterface();
            const container = document.getElementById('doj-player-container');
            const title = document.querySelector('.doj-media-title');
     
            title.textContent = fileData.url.split('/').pop();
            container.innerHTML = ''; // Clear previous
     
            let element;
            if (fileData.category === 'video') {
                element = document.createElement('video');
                element.controls = true;
                element.autoplay = true;
                element.src = fileData.url;
            } else if (fileData.category === 'audio') {
                element = document.createElement('audio');
                element.controls = true;
                element.autoplay = true;
                element.src = fileData.url;
                // Add visualizer or icon for audio
                container.style.background = '#1a1a1a';
            } else if (fileData.category === 'image') {
                element = document.createElement('img');
                element.src = fileData.url;
                element.style.objectFit = 'contain';
            }
     
            if (element) {
                container.appendChild(element);
                modal.style.display = 'flex';
                // Trigger reflow for transition
                modal.offsetHeight;
                modal.classList.add('active');
            }
        }
     
        // Inject inline result under a link
        function injectInlineResult(linkElement, fileData) {
            // Check if already injected
            if (linkElement.nextSibling && linkElement.nextSibling.classList && linkElement.nextSibling.classList.contains('doj-inline-result')) {
                return;
            }
     
            const container = document.createElement('div');
            container.className = 'doj-inline-result';
     
            const filename = fileData.url.split('/').pop();
            const canPlay = ['video', 'audio', 'image'].includes(fileData.category);
     
            container.innerHTML = `
                <div class="doj-inline-icon">${getCategoryIcon(fileData.category)}</div>
                <div class="doj-inline-info">
                    <div class="doj-inline-name">${filename}</div>
                    <div class="doj-inline-meta">${(fileData.size / 1024 / 1024).toFixed(1)} MB • ${fileData.category}</div>
                </div>
                <div class="doj-inline-actions">
                    ${canPlay ?
                    `<button class="doj-file-dl play-btn" style="background: linear-gradient(135deg, #10b981, #059669); padding: 6px 12px;">
                            ▶️ Play
                        </button>` : ''}
                    <button class="doj-file-dl download-btn" style="background: rgba(255,255,255,0.1); padding: 6px 12px;">
                        ⬇️ Download
                    </button>
                </div>
            `;
     
            // Events
            if (canPlay) {
                container.querySelector('.play-btn').onclick = (e) => {
                    e.preventDefault();
                    e.stopPropagation();
                    playMedia(fileData);
                };
            }
     
            container.querySelector('.download-btn').onclick = (e) => {
                e.preventDefault();
                e.stopPropagation();
                downloadFile(fileData);
            };
     
            // Insert after the link
            // We put a line break before it to ensure it sits below
            const br = document.createElement('br');
            if (linkElement.parentNode) {
                linkElement.parentNode.insertBefore(br, linkElement.nextSibling);
                linkElement.parentNode.insertBefore(container, br.nextSibling);
            }
        }
     
        // Close Player
        function closePlayer() {
            const modal = document.getElementById('doj-media-modal');
            if (modal) {
                modal.classList.remove('active');
                setTimeout(() => {
                    modal.style.display = 'none';
                    document.getElementById('doj-player-container').innerHTML = ''; // Stop playback
                }, 300);
            }
        }
     
        // Scan current page (Refactored for BFS)
        async function scanCurrentPage() {
            console.log('Scanning current page for files (BFS)...');
     
            const pdfLinks = Array.from(document.querySelectorAll('a[href*=".pdf"]'));
            console.log(`Found ${pdfLinks.length} PDF links to check`);
     
            if (pdfLinks.length === 0) {
                alert('No PDF links found on this page');
                return;
            }
     
            updateProgress(0, 100, 'Starting BFS scan...');
     
            // 1. Identify active extensions
            const activeExtensions = ALL_EXTENSIONS.filter(ext => {
                const category = getFileCategory(ext);
                return CONFIG.ENABLED_TYPES[category] && CONFIG.ENABLED_EXTENSIONS[ext] !== false;
            });
     
            console.log(`Will scan ${activeExtensions.length} active extensions.`);
     
            // 2. Iterate Extensions (Outer Loop)
            for (let extIndex = 0; extIndex < activeExtensions.length; extIndex++) {
                const extension = activeExtensions[extIndex];
     
                // Check if we even need to run this pass (if all links are resolved)
                if (resolvedLinks.size === pdfLinks.length) {
                    console.log('All links resolved! Stopping early.');
                    break;
                }
     
                updateProgress(0, 100, `Pass ${extIndex + 1}/${activeExtensions.length}: Checking for ${extension}...`);
     
                // 3. Iterate Links (Inner Loop)
                for (let linkIndex = 0; linkIndex < pdfLinks.length; linkIndex++) {
                    const link = pdfLinks[linkIndex];
                    const pdfUrl = link.href;
     
                    // Skip if already found a file for this link
                    if (resolvedLinks.has(pdfUrl)) {
                        continue;
                    }
     
                    // Detailed progress update
                    // Calculate total progress: (ExtIndex * TotalLinks + LinkIndex) / (TotalTypes * TotalLinks)
                    const totalSteps = activeExtensions.length * pdfLinks.length;
                    const currentStep = (extIndex * pdfLinks.length) + linkIndex;
                    updateProgress(currentStep, totalSteps, `Pass ${extIndex + 1}/${activeExtensions.length}: Checking ${extension}`, `${linkIndex + 1}/${pdfLinks.length}`);
     
                    // Check file
                    const fileData = await testFileUrl(pdfUrl, extension);
     
                    if (fileData.success) {
                        console.log(`Found file:`, fileData.url);
                        addFileToResults(fileData);
                        injectInlineResult(link, fileData);
     
                        // Mark this link as resolved!
                        resolvedLinks.add(pdfUrl);
     
                    } else if (fileData.reason === 'blocked') {
                        console.error('Scan blocked by server:', fileData.status);
                        const progressText = document.getElementById('doj-progress-text');
                        const progressBar = document.getElementById('doj-progress-bar');
                        if (progressText) {
                            progressText.innerHTML = `⚠️ <span style="color: #ef4444; font-weight: bold;">RATE LIMITED / BLOCKED (${fileData.status})</span><br>Last check: ${fileData.extension}`;
                        }
                        if (progressBar) {
                            progressBar.style.backgroundColor = '#ef4444';
                        }
                        alert(`⚠️ SCAN STOPPED: The server blocked a request (${fileData.status}).\n\nThis usually means "Rate Limited" or "Robot Check".\n\nWait a few minutes before trying again.`);
                        return; // STOP SCANNING
                    }
     
                    // HUMAN-LIKE JITTER
                    await randomDelay(CONFIG.DELAY_MIN || 200, CONFIG.DELAY_MAX || 500);
                }
            }
     
            updateProgress(100, 100, `Done! Found ${downloadStats.found} files`);
     
        }
     
     
     
        // Handle SPA/AJAX Navigation
        function initNavigationObserver() {
            let lastUrl = location.href;
            let timeout;
     
            const observer = new MutationObserver((mutations) => {
                const url = location.href;
     
                // 1. Check URL Change
                if (url !== lastUrl) {
                    lastUrl = url;
                    console.log('URL changed to:', url);
                    handleNavigation();
                    return;
                }
     
                // 2. Check Content Changes (AJAX load without URL change)
                if (timeout) clearTimeout(timeout);
                timeout = setTimeout(() => {
                    // If content changed significantly (new scanned state check)
     
                    // If we detect new content
                    const currentPdfs = Array.from(document.querySelectorAll('a[href*=".pdf"]'));
                    const newContent = currentPdfs.some(link => !processedLinks.has(link.href));
     
     
                }, 500);
            });
     
            observer.observe(document.body, { subtree: true, childList: true });
     
            // Backup: History API patching
            const pushState = history.pushState;
            history.pushState = function () {
                pushState.apply(history, arguments);
                handleNavigation();
            };
     
            const replaceState = history.replaceState;
            history.replaceState = function () {
                replaceState.apply(history, arguments);
                handleNavigation();
            };
     
            window.addEventListener('popstate', handleNavigation);
        }
     
        function handleNavigation() {
            // Clear previous results
            foundFiles.length = 0;
            downloadStats = { found: 0, downloaded: 0, failed: 0 };
            document.getElementById('doj-file-list').innerHTML = '';
            updateStats(); // Reset stats display
            // Clear resolved links
            resolvedLinks.clear();
     
            // Reset progress bar
            const progressContainer = document.getElementById('doj-progress-container');
            if (progressContainer) progressContainer.style.display = 'none';
     
            // Check new page status
            setTimeout(() => {
                // Handle navigation
            }, 500);
        }
     
        // Initialize
        function init() {
            console.log('DOJ File Detector v1.2 (BFS Settings): Initializing...');
     
            initConfig();
     
            setTimeout(() => {
                createMainInterface();
                createPlayerInterface();
                initNavigationObserver();
                console.log('DOJ File Detector: Ready!');
            }, 1000);
        }
     
        init();
     
    })();

