"""
PhantomGuard AI - Configuration
"""

import os
from datetime import timedelta

# Flask Configuration
FLASK_ENV = os.getenv('FLASK_ENV', 'development')
DEBUG = FLASK_ENV == 'development'

# JWT Configuration
JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'your-super-secret-key-change-in-production')
JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=2)

# File Upload Configuration
MAX_CONTENT_LENGTH = 500 * 1024 * 1024  # 500 MB
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'storage/encrypted_files')
ALLOWED_EXTENSIONS = {
    'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 'docx',
    'xls', 'xlsx', 'zip', 'rar', 'csv', 'json', 'mp3', 'mp4',
    'avi', 'mov', 'pptx', 'ppt', 'exe', 'bin', '7z', 'gz'
}

# Database Configuration
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'database/phantomguard.db')
DATABASE_BACKUP_PATH = os.path.join(os.path.dirname(__file__), 'database/backups')

# Encryption Configuration
ENCRYPTION_ALGORITHM = 'AES-256-GCM'
ENCRYPTION_KEY_LENGTH = 32  # 256 bits
ENCRYPTION_NONCE_LENGTH = 12  # 96 bits
PBKDF2_ITERATIONS = 480000

# AI Configuration
AI_MODEL_TYPE = 'IsolationForest'
AI_CONTAMINATION = 0.1
RISK_SCORE_THRESHOLD_HIGH = 70
RISK_SCORE_THRESHOLD_CRITICAL = 85

# Security Configuration
PASSWORD_MIN_LENGTH = 8
PASSWORD_REQUIRE_UPPERCASE = True
PASSWORD_REQUIRE_LOWERCASE = True
PASSWORD_REQUIRE_NUMBERS = True
PASSWORD_REQUIRE_SYMBOLS = True

# Session Configuration
SESSION_TIMEOUT_MINUTES = 30
MAX_LOGIN_ATTEMPTS = 5
LOCKOUT_DURATION_MINUTES = 15

# CORS Configuration
CORS_ORIGINS = [
    'http://localhost:3000',
    'http://localhost:8000',
    'http://127.0.0.1:3000',
    'http://127.0.0.1:8000',
    'http://localhost',
    'http://127.0.0.1'
]

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE_PATH = os.path.join(os.path.dirname(__file__), 'storage/logs/security.log')
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10 MB
LOG_BACKUP_COUNT = 5

# Biometric Configuration
FACE_RECOGNITION_ENABLED = True
FACE_RECOGNITION_TOLERANCE = 0.6

# Email Configuration (Optional)
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
SMTP_USERNAME = os.getenv('SMTP_USERNAME', '')
SMTP_PASSWORD = os.getenv('SMTP_PASSWORD', '')

# Server Configuration
HOST = '127.0.0.1'
PORT = 5000
WORKERS = 4
