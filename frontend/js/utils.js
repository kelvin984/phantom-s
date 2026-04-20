/* ========================================
   PHANTOMGUARD AI - UTILITY JS
   ======================================== */

// Utility functions for frontend

class PhantomGuardUtils {
    static API_BASE = 'http://localhost:5000';
    
    // Get auth token
    static getToken() {
        return localStorage.getItem('token');
    }
    
    // Get user ID
    static getUserId() {
        return localStorage.getItem('user_id');
    }
    
    // Check if authenticated
    static isAuthenticated() {
        return !!this.getToken();
    }
    
    // Redirect to login if not authenticated
    static requireAuth() {
        if (!this.isAuthenticated()) {
            window.location.href = '../index.html';
        }
    }
    
    // API call with auth
    static async apiCall(endpoint, method = 'GET', body = null) {
        const options = {
            method,
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${this.getToken()}`
            }
        };
        
        if (body) {
            options.body = JSON.stringify(body);
        }
        
        const response = await fetch(`${this.API_BASE}${endpoint}`, options);
        return response;
    }
    
    // Format file size
    static formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return Math.round((bytes / Math.pow(k, i)) * 100) / 100 + ' ' + sizes[i];
    }
    
    // Format timestamp
    static formatTimestamp(timestamp) {
        const date = new Date(timestamp * 1000 || timestamp);
        return date.toLocaleString();
    }
    
    // Generate random ID
    static generateId() {
        return 'id_' + Math.random().toString(36).substr(2, 9);
    }
    
    // Sanitize input (XSS prevention)
    static sanitizeInput(str) {
        const div = document.createElement('div');
        div.textContent = str;
        return div.innerHTML;
    }
    
    // Copy to clipboard
    static copyToClipboard(text) {
        navigator.clipboard.writeText(text).then(() => {
            console.log('Copied to clipboard');
        });
    }
    
    // Show notification
    static notify(message, type = 'info', duration = 3000) {
        const notification = document.createElement('div');
        notification.className = `notification notification-${type}`;
        notification.innerHTML = `
            <div class="notification-content">
                <span>${message}</span>
            </div>
        `;
        
        document.body.appendChild(notification);
        
        setTimeout(() => {
            notification.classList.add('show');
        }, 10);
        
        setTimeout(() => {
            notification.classList.remove('show');
            setTimeout(() => notification.remove(), 300);
        }, duration);
    }
    
    // Logout
    static logout() {
        localStorage.removeItem('token');
        localStorage.removeItem('user_id');
        window.location.href = '../index.html';
    }
}

// Export for use
if (typeof module !== 'undefined' && module.exports) {
    module.exports = PhantomGuardUtils;
}
