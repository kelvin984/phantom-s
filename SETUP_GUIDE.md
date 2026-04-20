# PhantomGuard AI - Installation & Setup Guide

## System Requirements

- **Python**: 3.8 or higher
- **OS**: Windows, macOS, or Linux
- **RAM**: 2GB minimum (4GB recommended)
- **Disk Space**: 2GB for project + additional for file storage
- **Browser**: Chrome, Firefox, Safari, or Edge (latest versions)

---

## Step-by-Step Installation

### 1. Prerequisites

#### Windows
```bash
# Install Python 3.8+ from https://www.python.org/
# Verify installation
python --version
```

#### macOS
```bash
# Install using Homebrew
brew install python3
python3 --version
```

#### Linux
```bash
sudo apt-get update
sudo apt-get install python3 python3-pip python3-venv
python3 --version
```

---

### 2. Navigate to Project Directory

```bash
cd "/path/to/PhantomGuard AI"
```

---

### 3. Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

---

### 4. Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all requirements
pip install -r requirements.txt
```

**Expected output**: All packages installed successfully

---

### 5. Prepare Directory Structure

```bash
# Verify directories exist
mkdir -p storage/encrypted_files
mkdir -p storage/logs
mkdir -p storage/sessions
mkdir -p database
```

---

### 6. Initialize Database

```bash
# Initialize SQLite database
python -c "from database.db_manager import DatabaseManager; db = DatabaseManager(); print('[✓] Database initialized')"
```

---

### 7. Start Backend Server

```bash
# Run Flask backend
python backend/app.py
```

**Expected output**:
```
============================================================
🔐 PHANTOMGUARD AI - BACKEND SERVER
============================================================
[INFO] Flask server starting...
[INFO] Host: 127.0.0.1
[INFO] Port: 5000
[DB] Database initialized successfully
============================================================
```

**Keep this terminal open** (don't close it)

---

### 8. Open Frontend in New Terminal/Tab

```bash
# Open a NEW terminal window/tab while backend is running

# Option A: Open directly in browser
# Navigate to: file:///.../PhantomGuard AI/frontend/index.html

# Option B: Serve with Python HTTP server
cd frontend
python -m http.server 8000
```

Then open browser to: `http://localhost:8000`

---

## Test the System

### Create Test Account

1. **Register**:
   - Username: `testguardian`
   - Email: `test@phantom.io`
   - Password: `Test@123456!` (must include uppercase, lowercase, number, symbol)

2. **Login**:
   - Use same email and password

3. **Upload File**:
   - Drag any file to upload area or click browse
   - File gets encrypted automatically
   - See encrypted file in "FILE MANAGER" tab

4. **Download File**:
   - Click "DOWNLOAD" button
   - File is decrypted and downloaded

5. **Check Logs**:
   - Navigate to "ACTIVITY LOGS"
   - See your login and file operations

6. **View AI Analysis**:
   - Navigate to "AI ANALYSIS"
   - See risk score and threat factors

---

## Checking Backend Logs

### View Security Events

```bash
# In a new terminal
cat storage/logs/security.log

# Or follow live updates (macOS/Linux)
tail -f storage/logs/security.log
```

---

## File Locations

### Frontend Files
```
frontend/
├── index.html              ← Main login page
├── pages/dashboard.html    ← Dashboard
├── css/
│   ├── style.css          ← Login styles
│   └── dashboard.css      ← Dashboard styles
└── js/
    ├── auth.js            ← Authentication
    ├── dashboard.js       ← Dashboard logic
    └── utils.js           ← Utilities
```

### Backend Files
```
backend/
├── app.py                 ← Main Flask app
├── modules/
│   ├── auth.py           ← User authentication
│   ├── file_manager.py   ← File operations
│   └── security_logger.py ← Activity logging
└── routes/               ← API endpoints
```

### Storage
```
storage/
├── encrypted_files/      ← Encrypted files stored here
├── logs/                 ← Security event logs
└── sessions/             ← Session data
```

---

## Troubleshooting

### Error: "No module named 'flask'"
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

### Error: "Address already in use port 5000"
```bash
# Backend already running, OR
# Port 5000 in use by another application

# Option 1: Kill process on port 5000 (UNIX)
lsof -ti:5000 | xargs kill -9

# Option 2: Change port in backend/app.py line ~300:
# app.run(port=5001)  # Use different port
```

### Error: "No such file or directory: 'storage/logs/security.log'"
```bash
# Create missing directories
mkdir -p storage/logs storage/encrypted_files storage/sessions
```

### Error: "Database file locked"
```bash
# Close any database connections and try again
# Or delete and reinitialize:
# rm database/phantomguard.db
# python -c "from database.db_manager import DatabaseManager; DatabaseManager()"
```

### Frontend not loading
```bash
# Ensure backend is running on http://localhost:5000
# Check browser console for CORS errors
# Try opening: file:///path/to/frontend/index.html directly
```

### Files not uploading
```bash
# Check file size is under 500MB
# Check file type is allowed (see config.py)
# Check storage/encrypted_files/ has write permissions
chmod -R 755 storage/
```

---

## Environment Variables (Optional)

Create `.env` file in project root:

```
FLASK_ENV=development
JWT_SECRET_KEY=your-secret-key-here
DATABASE_PATH=database/phantomguard.db
UPLOAD_FOLDER=storage/encrypted_files
LOG_LEVEL=INFO
```

---

## Running in Production

### 1. Change Configuration

Edit `config.py`:
```python
FLASK_ENV = 'production'
DEBUG = False
JWT_SECRET_KEY = 'generate-new-random-secret'
```

### 2. Use Production Server

```bash
# Install production server
pip install gunicorn

# Run with gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 backend.app:app
```

### 3. Enable HTTPS

```bash
# Install certbot
pip install certbot

# Get SSL certificate
certbot certonly --standalone -d yourdomain.com
```

### 4. Use Reverse Proxy (Nginx)

```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;

    ssl_certificate /path/to/cert.pem;
    ssl_certificate_key /path/to/key.pem;

    location / {
        proxy_pass http://127.0.0.1:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

## Performance Tips

1. **Increase PBKDF2 iterations** for stronger encryption (slower)
2. **Use PostgreSQL** instead of SQLite for production
3. **Enable caching** for static files
4. **Use CDN** for frontend assets
5. **Implement rate limiting** on API endpoints
6. **Use async workers** with Gunicorn

---

## Security Checklist

- [ ] Changed JWT_SECRET_KEY
- [ ] Enabled HTTPS/SSL
- [ ] Created strong admin password
- [ ] Set up database backups
- [ ] Enabled CORS only for trusted domains
- [ ] Set file size limits appropriately  
- [ ] Reviewed security logs regularly
- [ ] Updated all dependencies
- [ ] Disabled debug mode in production
- [ ] Set up monitoring/alerts

---

## Next Steps

1. **Test thoroughly** - Try all features
2. **Review logs** - Check security events
3. **Customize** - Modify themes and features
4. **Deploy** - Move to production server
5. **Monitor** - Watch for issues and threats
6. **Backup** - Regular database backups

---

## Additional Resources

- **Flask Documentation**: https://flask.palletsprojects.com/
- **Cryptography**: https://cryptography.io/
- **Scikit-learn**: https://scikit-learn.org/
- **SQLite**: https://www.sqlite.org/
- **JWT**: https://jwt.io/

---

## Support

If you encounter issues:

1. Check error messages in terminal/console
2. Review logs in `storage/logs/security.log`
3. Check browser developer console (F12)
4. Verify all dependencies installed
5. Ensure backend is running

---

**Setup Complete! PhantomGuard AI is ready to use. 🔐**
