/* ========================================
   PHANTOMGUARD AI - AUTHENTICATION JS
   ======================================== */

const API_BASE = 'http://localhost:5000';

// Tab switching
function switchTab(tabName) {
    document.querySelectorAll('.auth-form').forEach(form => form.classList.remove('active'));
    document.querySelectorAll('.tab-btn').forEach(btn => btn.classList.remove('active'));
    
    document.getElementById(tabName).classList.add('active');
    event.target.classList.add('active');
    
    addLogEntry(`[UI] Switched to ${tabName.toUpperCase()} interface`, 'info');
}

// Password strength indicator
document.getElementById('register-password')?.addEventListener('input', function() {
    const password = this.value;
    let strength = 0;
    
    if (password.length >= 8) strength += 20;
    if (password.length >= 12) strength += 20;
    if (/[a-z]/.test(password)) strength += 15;
    if (/[A-Z]/.test(password)) strength += 15;
    if (/[0-9]/.test(password)) strength += 15;
    if (/[^a-zA-Z0-9]/.test(password)) strength += 15;
    
    const bar = document.getElementById('strength-bar');
    bar.style.width = Math.min(strength, 100) + '%';
    
    if (strength < 40) {
        bar.style.background = '#ff6b00';
        bar.style.boxShadow = '0 0 10px rgba(255, 107, 0, 0.5)';
    } else if (strength < 70) {
        bar.style.background = '#ffaa00';
        bar.style.boxShadow = '0 0 10px rgba(255, 170, 0, 0.5)';
    } else {
        bar.style.background = '#00ff41';
        bar.style.boxShadow = '0 0 10px rgba(0, 255, 65, 0.5)';
    }
});

// Validate password requirements
function validatePassword(password) {
    const requirements = {
        minLength: password.length >= 8,
        hasUppercase: /[A-Z]/.test(password),
        hasLowercase: /[a-z]/.test(password),
        hasNumbers: /[0-9]/.test(password),
        hasSymbols: /[^a-zA-Z0-9]/.test(password)
    };
    
    return Object.values(requirements).every(req => req);
}

// Handle Login
async function handleLogin(event) {
    event.preventDefault();
    
    const email = document.getElementById('login-email').value;
    const password = document.getElementById('login-password').value;
    
    addLogEntry(`[AUTH] Initiating authentication for: ${email}`, 'info');
    
    try {
        const response = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Store token
            localStorage.setItem('token', data.token);
            localStorage.setItem('user_id', data.user_id);
            
            showMessage('login-message', `✔ Authentication successful! Redirecting...`, 'success');
            addLogEntry(`[SUCCESS] User ${email} authenticated | Risk Score: ${data.risk_score}`, 'success');
            
            // Redirect to dashboard after brief delay
            setTimeout(() => {
                window.location.href = 'pages/dashboard.html';
            }, 1500);
        } else {
            showMessage('login-message', `✘ ${data.message || 'Authentication failed'}`, 'error');
            addLogEntry(`[WARNING] Failed login attempt for ${email}`, 'warning');
        }
    } catch (error) {
        console.error('Login error:', error);
        showMessage('login-message', '✘ Connection error. Is backend running?', 'error');
        addLogEntry(`[ERROR] ${error.message}`, 'error');
    }
}

// Handle Register
async function handleRegister(event) {
    event.preventDefault();
    
    const username = document.getElementById('register-username').value;
    const email = document.getElementById('register-email').value;
    const password = document.getElementById('register-password').value;
    const passwordConfirm = document.getElementById('register-password-confirm').value;
    
    // Validation
    if (password !== passwordConfirm) {
        showMessage('register-message', '✘ Passwords do not match', 'error');
        return;
    }
    
    if (!validatePassword(password)) {
        showMessage('register-message', 
            '✘ Password must contain: 8+ chars, uppercase, lowercase, numbers, symbols', 'error');
        return;
    }
    
    if (username.length < 3) {
        showMessage('register-message', '✘ Username must be at least 3 characters', 'error');
        return;
    }
    
    addLogEntry(`[AUTH] Initiating user registration: ${username}`, 'info');
    
    try {
        const response = await fetch(`${API_BASE}/api/auth/register`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ username, email, password })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showMessage('register-message', 
                `✔ Registration successful! Guardian "${username}" initialized. Login now.`, 'success');
            addLogEntry(`[SUCCESS] New guardian registered: ${username}`, 'success');
            
            // Clear form and switch to login
            document.getElementById('register-email').value = '';
            document.getElementById('register-password').value = '';
            document.getElementById('register-password-confirm').value = '';
            
            setTimeout(() => {
                switchTab('login');
            }, 2000);
        } else {
            showMessage('register-message', `✘ ${data.message}`, 'error');
            addLogEntry(`[ERROR] Registration failed: ${data.message}`, 'error');
        }
    } catch (error) {
        console.error('Register error:', error);
        showMessage('register-message', '✘ Connection error', 'error');
        addLogEntry(`[ERROR] ${error.message}`, 'error');
    }
}

// Show message function
function showMessage(elementId, message, type) {
    const msgEl = document.getElementById(elementId);
    msgEl.textContent = message;
    msgEl.className = `message ${type}`;
}

// Add log entry to terminal
function addLogEntry(message, type = 'info') {
    const logContent = document.getElementById('log-content');
    const logLine = document.createElement('div');
    logLine.className = 'log-line';
    
    const timestamp = new Date().toLocaleTimeString();
    logLine.textContent = `[${timestamp}] ${message}`;
    
    logContent.appendChild(logLine);
    logContent.scrollTop = logContent.scrollHeight;
}

// Check if logged in on page load
window.addEventListener('load', () => {
    const token = localStorage.getItem('token');
    if (token && !window.location.pathname.includes('index.html')) {
        // Already logged in
    }
});
