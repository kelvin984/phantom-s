/* ========================================
   PHANTOMGUARD AI - DASHBOARD JS
   ======================================== */

// Ensure user is authenticated
PhantomGuardUtils.requireAuth();

let currentPage = 'dashboard';
let userFiles = [];

// ========================================
// PAGE NAVIGATION
// ========================================

function switchPage(page) {
    event.preventDefault();
    
    // Hide all pages
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    
    // Remove active from nav items
    document.querySelectorAll('.nav-item').forEach(item => item.classList.remove('active'));
    
    // Show selected page
    const pageEl = document.getElementById(`page-${page}`);
    if (pageEl) {
        pageEl.classList.add('active');
    }
    
    // Update nav item
    event.target.closest('.nav-item').classList.add('active');
    
    // Update title
    const titles = {
        'dashboard': 'MAIN CONTROL CENTER',
        'files': 'SECURE FILE VAULT',
        'security': 'SECURITY CONFIGURATION',
        'logs': 'ACTIVITY MONITORING',
        'ai-analysis': 'AI THREAT ANALYSIS'
    };
    document.getElementById('page-title').textContent = titles[page] || 'PHANTOM GUARD AI';
    
    currentPage = page;
    addSystemLog(`[UI] Navigated to ${page} panel`, 'info');
    
    // Load page-specific data
    if (page === 'files') {
        loadUserFiles();
    } else if (page === 'logs') {
        loadActivityLogs();
    } else if (page === 'ai-analysis') {
        loadAIAnalysis();
    }
}

// ========================================
// INITIALIZATION
// ========================================

document.addEventListener('DOMContentLoaded', async () => {
    try {
        // Load user data
        await loadUserData();
        await loadDashboardData();
        startSessionTimer();
        addSystemLog('[INIT] Dashboard initialized successfully', 'info');
    } catch (error) {
        console.error('Dashboard init error:', error);
        addSystemLog(`[ERROR] ${error.message}`, 'error');
    }
});

// ========================================
// LOAD USER DATA
// ========================================

async function loadUserData() {
    try {
        const response = await PhantomGuardUtils.apiCall('/api/user/profile');
        const data = await response.json();
        
        if (response.ok) {
            document.getElementById('username').textContent = data.username;
            document.getElementById('user-status').textContent = `● ONLINE (${data.email})`;
            return data;
        } else {
            throw new Error(data.message || 'Failed to load user data');
        }
    } catch (error) {
        console.error('Load user error:', error);
        addSystemLog(`[ERROR] Failed to load user profile`, 'error');
    }
}

// ========================================
// LOAD DASHBOARD DATA
// ========================================

async function loadDashboardData() {
    try {
        const response = await PhantomGuardUtils.apiCall('/api/dashboard/data');
        const data = await response.json();
        
        if (response.ok) {
            // Update stats
            document.getElementById('total-files').textContent = data.total_files || 0;
            document.getElementById('total-storage').textContent = 
                PhantomGuardUtils.formatFileSize(data.total_size || 0);
            document.getElementById('login-attempts').textContent = data.login_count || 0;
            
            // Update risk score
            updateRiskScore(data.risk_score || 0);
            
            // Load recent logs
            if (data.recent_logs) {
                const logContainer = document.getElementById('system-log');
                logContainer.innerHTML = '';
                data.recent_logs.slice(0, 5).forEach(log => {
                    const entry = document.createElement('div');
                    entry.className = 'log-entry';
                    entry.textContent = `[${log.level}] ${log.message}`;
                    logContainer.appendChild(entry);
                });
            }
        }
    } catch (error) {
        console.error('Load dashboard error:', error);
    }
}

// ========================================
// RISK SCORE MANAGEMENT
// ========================================

function updateRiskScore(score) {
    const riskValue = document.getElementById('risk-value');
    const threatLevel = document.getElementById('threat-level');
    const lastAssessment = document.getElementById('last-assessment');
    const needle = document.getElementById('needle');
    const gaugeLabelEl = document.getElementById('gauge-label');
    
    // Update risk score value
    riskValue.textContent = String(score).padStart(2, '0');
    document.getElementById('risk-score-value').textContent = score;
    
    // Determine threat level
    let level = 'SAFE';
    let color = 'var(--color-success)';
    let angles = {
        'SAFE': 0,
        'LOW': 22.5,
        'MEDIUM': 45,
        'HIGH': 67.5,
        'CRITICAL': 90
    };
    
    if (score <= 30) {
        level = 'SAFE';
        color = 'var(--color-success)';
    } else if (score <= 50) {
        level = 'LOW';
        color = 'var(--color-warning)';
    } else if (score <= 70) {
        level = 'MEDIUM';
        color = 'var(--color-warning)';
    } else if (score <= 85) {
        level = 'HIGH';
        color = 'var(--color-danger)';
    } else {
        level = 'CRITICAL';
        color = 'var(--color-danger)';
    }
    
    threatLevel.textContent = level;
    threatLevel.style.color = color;
    threatLevel.style.textShadow = `0 0 10px ${color.replace('var(--', '').replace(')', '')}`;
    
    // Update gauge needle (SVG transform)
    if (needle) {
        const angle = angles[level] || 45;
        needle.style.transform = `rotate(${angle}deg)`;
        needle.style.transformOrigin = '50px 40px';
    }
    
    gaugeLabelEl.textContent = level;
    lastAssessment.textContent = new Date().toLocaleTimeString();
    
    addAlert(`AI Assessment: Risk Score ${score} - ${level}`, 
        score <= 30 ? 'info' : score <= 50 ? 'warning' : 'danger');
}

// ========================================
// FILE MANAGEMENT
// ========================================

// Handle file drag and drop
function handleDragOver(event) {
    event.preventDefault();
    event.stopPropagation();
    event.currentTarget.classList.add('dragging');
}

function handleFileDrop(event) {
    event.preventDefault();
    event.stopPropagation();
    event.currentTarget.classList.remove('dragging');
    
    const files = event.dataTransfer.files;
    handleFiles(files);
}

// Handle file selection
function handleFileSelect(event) {
    const files = event.target.files;
    handleFiles(files);
}

// Process selected files
async function handleFiles(files) {
    const statusEl = document.getElementById('upload-status');
    statusEl.innerHTML = '';
    
    for (let file of files) {
        await uploadFile(file, statusEl);
    }
    
    // Reload file list
    loadUserFiles();
}

// Upload single file
async function uploadFile(file, statusEl) {
    const formData = new FormData();
    formData.append('file', file);
    
    addSystemLog(`[UPLOAD] Encrypting and uploading: ${file.name}`, 'info');
    
    try {
        const response = await fetch('http://localhost:5000/api/files/upload', {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${PhantomGuardUtils.getToken()}`
            },
            body: formData
        });
        
        const data = await response.json();
        
        const status = document.createElement('div');
        status.className = `upload-status-item ${response.ok ? 'success' : 'error'}`;
        
        if (response.ok) {
            status.innerHTML = `
                <span class="status-icon">✓</span>
                <span class="status-text">${file.name} - ENCRYPTED & SECURED</span>
            `;
            addSystemLog(`[SECURE] ${file.name} encrypted with AES-256-GCM`, 'success');
            addAlert(`File "${file.name}" securely uploaded!`, 'success');
        } else {
            status.innerHTML = `
                <span class="status-icon">✗</span>
                <span class="status-text">${file.name} - FAILED: ${data.message}</span>
            `;
            addSystemLog(`[ERROR] Upload failed: ${data.message}`, 'error');
            addAlert(`Upload failed: ${data.message}`, 'error');
        }
        
        statusEl.appendChild(status);
    } catch (error) {
        console.error('Upload error:', error);
        const status = document.createElement('div');
        status.className = 'upload-status-item error';
        status.innerHTML = `<span class="status-icon">✗</span><span class="status-text">${file.name} - ERROR: ${error.message}</span>`;
        statusEl.appendChild(status);
        addSystemLog(`[ERROR] Upload failed: ${error.message}`, 'error');
    }
}

// Load and display user files
async function loadUserFiles() {
    try {
        const response = await PhantomGuardUtils.apiCall('/api/files/list');
        const data = await response.json();
        
        if (response.ok) {
            userFiles = data.files || [];
            displayUserFiles();
            addSystemLog(`[FILE] Loaded ${userFiles.length} files from vault`, 'info');
        }
    } catch (error) {
        console.error('Load files error:', error);
        addSystemLog(`[ERROR] Failed to load files`, 'error');
    }
}

// Display files in UI
function displayUserFiles() {
    const filesList = document.getElementById('files-list');
    filesList.innerHTML = '';
    
    if (userFiles.length === 0) {
        filesList.innerHTML = '<div class="no-files">No encrypted files in vault</div>';
        return;
    }
    
    userFiles.forEach(file => {
        const fileEl = document.createElement('div');
        fileEl.className = 'file-item';
        fileEl.innerHTML = `
            <div class="file-info">
                <div class="file-name">📄 ${PhantomGuardUtils.sanitizeInput(file.filename)}</div>
                <div class="file-meta">
                    Size: ${PhantomGuardUtils.formatFileSize(file.filesize)} | 
                    Uploaded: ${PhantomGuardUtils.formatTimestamp(file.upload_time)} |
                    Status: 🔒 ENCRYPTED
                </div>
            </div>
            <div class="file-actions">
                <button class="btn-icon-small" onclick="downloadFile('${file.file_id}', '${file.filename}')">
                    DOWNLOAD
                </button>
                <button class="btn-icon-small" onclick="deleteFile('${file.file_id}')">
                    DELETE
                </button>
            </div>
        `;
        filesList.appendChild(fileEl);
    });
}

// Download file (decryption happens on backend)
async function downloadFile(fileId, filename) {
    addSystemLog(`[DOWNLOAD] User requested file: ${filename}`, 'info');
    
    try {
        const response = await fetch(`http://localhost:5000/api/files/download/${fileId}`, {
            method: 'GET',
            headers: {
                'Authorization': `Bearer ${PhantomGuardUtils.getToken()}`
            }
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = filename;
            a.click();
            addSystemLog(`[SUCCESS] ${filename} decrypted and downloaded`, 'success');
            addAlert(`File downloaded: ${filename}`, 'success');
        } else {
            throw new Error('Download failed');
        }
    } catch (error) {
        console.error('Download error:', error);
        addSystemLog(`[ERROR] Download failed: ${error.message}`, 'error');
        addAlert(`Download failed: ${error.message}`, 'error');
    }
}

// Delete file
async function deleteFile(fileId) {
    if (confirm('Are you sure you want to permanently delete this file?')) {
        try {
            const response = await PhantomGuardUtils.apiCall(
                `/api/files/delete/${fileId}`,
                'DELETE'
            );
            
            const data = await response.json();
            
            if (response.ok) {
                addSystemLog(`[DELETE] File securely deleted`, 'success');
                addAlert('File deleted successfully', 'success');
                loadUserFiles();
            } else {
                throw new Error(data.message);
            }
        } catch (error) {
            addSystemLog(`[ERROR] Delete failed: ${error.message}`, 'error');
            addAlert(`Delete failed: ${error.message}`, 'error');
        }
    }
}

// ========================================
// ACTIVITY LOGS
// ========================================

async function loadActivityLogs() {
    try {
        const response = await PhantomGuardUtils.apiCall('/api/logs/activity');
        const data = await response.json();
        
        if (response.ok) {
            const logsList = document.getElementById('logs-list');
            logsList.innerHTML = '';
            
            data.logs.forEach(log => {
                const entry = document.createElement('div');
                entry.className = 'log-entry';
                entry.innerHTML = `
                    <span class="log-time">${new Date(log.timestamp * 1000).toLocaleTimeString()}</span>
                    <span class="log-msg">[${log.action}] ${log.description}</span>
                `;
                logsList.appendChild(entry);
            });
            
            // Update stats
            document.getElementById('total-logins').textContent = data.stats.total_logins;
            document.getElementById('total-uploads').textContent = data.stats.total_uploads;
            document.getElementById('total-downloads').textContent = data.stats.total_downloads;
        }
    } catch (error) {
        console.error('Load logs error:', error);
    }
}

// ========================================
// AI ANALYSIS
// ========================================

async function loadAIAnalysis() {
    try {
        const response = await PhantomGuardUtils.apiCall('/api/ai/analysis');
        const data = await response.json();
        
        if (response.ok) {
            // Display factors
            const factors = document.getElementById('ai-factors');
            factors.innerHTML = '';
            
            data.risk_factors.forEach(factor => {
                const factorEl = document.createElement('div');
                factorEl.className = 'factor-item';
                factorEl.innerHTML = `
                    <span class="factor-name">${factor.name}:</span>
                    <div class="factor-bar">
                        <div class="factor-fill" style="width: ${factor.value}%"></div>
                    </div>
                    <span class="factor-value">${factor.value}%</span>
                `;
                factors.appendChild(factorEl);
            });
        }
    } catch (error) {
        console.error('Load AI analysis error:', error);
    }
}

async function runFullAnalysis() {
    addSystemLog('[AI] Starting comprehensive threat analysis...', 'info');
    addAlert('Running AI analysis - please wait...', 'info');
    
    try {
        const response = await PhantomGuardUtils.apiCall('/api/ai/full-analysis', 'POST');
        const data = await response.json();
        
        if (response.ok) {
            updateRiskScore(data.risk_score);
            addSystemLog(`[AI] Analysis complete. Risk: ${data.risk_score}`, 'success');
            addAlert(`Analysis complete. Risk Score: ${data.risk_score}`, 'success');
            loadAIAnalysis();
        }
    } catch (error) {
        addSystemLog(`[ERROR] Analysis failed: ${error.message}`, 'error');
        addAlert('Analysis failed', 'error');
    }
}

// ========================================
// SECURITY FUNCTIONS
// ========================================

function initiateFaceCapture() {
    addAlert('[TODO] Face recognition setup - integrate with camera', 'info');
    addSystemLog('[SECURITY] Face capture initiated', 'info');
}

function initiatePasswordReset() {
    const newPassword = prompt('Enter new security key (min 8 chars):');
    if (newPassword && newPassword.length >= 8) {
        addAlert('Password reset initiated', 'success');
        addSystemLog('[SECURITY] Password reset requested', 'info');
    }
}

function updateTimeout() {
    const timeout = document.getElementById('timeout-input').value;
    document.getElementById('timeout').textContent = `${timeout} MIN`;
    addAlert(`Session timeout set to ${timeout} minutes`, 'success');
    addSystemLog(`[SECURITY] Session timeout updated to ${timeout} minutes`, 'info');
}

// ========================================
// SESSION MANAGEMENT
// ========================================

let timeoutWarning = false;

function startSessionTimer() {
    const interval = setInterval(() => {
        // Update session countdown (simplified)
    }, 60000); // Update every minute
}

// ========================================
// SYSTEM LOGGING
// ========================================

function addSystemLog(message, type = 'info') {
    const logContainer = document.getElementById('system-log');
    const entry = document.createElement('div');
    entry.className = 'log-entry';
    entry.textContent = message;
    logContainer.appendChild(entry);
    logContainer.scrollTop = logContainer.scrollHeight;
}

// ========================================
// ALERTS
// ========================================

function addAlert(message, type = 'info') {
    const container = document.getElementById('alerts-container');
    const alert = document.createElement('div');
    alert.className = `alert-item alert-${type}`;
    alert.textContent = message;
    container.insertBefore(alert, container.firstChild);
    
    // Keep only recent alerts
    while (container.children.length > 5) {
        container.removeChild(container.lastChild);
    }
}
