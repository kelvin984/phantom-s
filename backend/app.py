"""
PhantomGuard AI - Flask Backend
Secure cloud storage with AI threat detection, encryption, and biometrics
"""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt_identity
import os
import sys
from datetime import datetime, timedelta
from functools import wraps

# Import custom modules
from modules.auth import AuthManager
from modules.file_manager import FileManager
from modules.security_logger import SecurityLogger
from security.encryption import EncryptionManager
from ai_engine.ai_engine import AIEngine
from database.db_manager import DatabaseManager

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['JWT_SECRET_KEY'] = 'your-super-secret-key-change-in-production'
app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(hours=2)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'storage/encrypted_files'

# Create upload folder if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('storage/sessions', exist_ok=True)
os.makedirs('storage/logs', exist_ok=True)

# Enable CORS
CORS(app, origins=['http://localhost:3000', 'http://localhost:8000', 'http://127.0.0.1:3000'])

# Initialize JWT
jwt = JWTManager(app)

# Initialize managers
db = DatabaseManager()
auth_manager = AuthManager(db)
file_manager = FileManager(db, app.config['UPLOAD_FOLDER'])
encryption_manager = EncryptionManager()
ai_engine = AIEngine()
security_logger = SecurityLogger()

print("[INIT] PhantomGuard AI Backend initialized")
print("[INIT] Database: SQLite")
print("[INIT] Encryption: AES-256-GCM")
print("[INIT] AI Engine: Active")

# ========================================
# ERROR HANDLERS
# ========================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'message': 'Endpoint not found', 'code': 404}), 404

@app.errorhandler(500)
def server_error(error):
    return jsonify({'message': 'Internal server error', 'code': 500}), 500

@app.errorhandler(401)
def unauthorized(error):
    return jsonify({'message': 'Unauthorized access', 'code': 401}), 401

# ========================================
# AUTHENTICATION ROUTES
# ========================================

@app.route('/api/auth/register', methods=['POST'])
def register():
    """User registration endpoint"""
    try:
        data = request.get_json()
        
        # Validate input
        if not all(k in data for k in ['username', 'email', 'password']):
            return jsonify({'message': 'Missing required fields'}), 400
        
        # Register user
        success, result = auth_manager.register_user(
            data['username'],
            data['email'],
            data['password']
        )
        
        if success:
            security_logger.log('USER_REGISTER', f'User {data["email"]} registered', 'info')
            return jsonify({
                'message': 'Registration successful',
                'user_id': result
            }), 201
        else:
            security_logger.log('USER_REGISTER', f'Registration failed: {result}', 'warning')
            return jsonify({'message': result}), 400
            
    except Exception as e:
        security_logger.log('USER_REGISTER', f'Error: {str(e)}', 'error')
        return jsonify({'message': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """User login endpoint"""
    try:
        data = request.get_json()
        
        if not all(k in data for k in ['email', 'password']):
            return jsonify({'message': 'Missing credentials'}), 400
        
        # Authenticate user
        success, result = auth_manager.authenticate_user(data['email'], data['password'])
        
        if success:
            user_id = result
            
            # Run AI risk assessment
            risk_score = ai_engine.assess_login_risk(user_id, request)
            
            # Create JWT token
            token = create_access_token(identity=user_id)
            
            # Log login
            security_logger.log('USER_LOGIN', f'User {user_id} logged in | Risk: {risk_score}', 'info')
            
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user_id': user_id,
                'risk_score': risk_score
            }), 200
        else:
            # Log failed login
            security_logger.log('USER_LOGIN', f'Failed login attempt: {data["email"]}', 'warning')
            return jsonify({'message': 'Invalid credentials'}), 401
            
    except Exception as e:
        security_logger.log('USER_LOGIN', f'Error: {str(e)}', 'error')
        return jsonify({'message': str(e)}), 500

@app.route('/api/auth/logout', methods=['POST'])
@jwt_required()
def logout():
    """User logout endpoint"""
    try:
        user_id = get_jwt_identity()
        security_logger.log('USER_LOGOUT', f'User {user_id} logged out', 'info')
        return jsonify({'message': 'Logged out successfully'}), 200
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# USER ROUTES
# ========================================

@app.route('/api/user/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """Get user profile"""
    try:
        user_id = get_jwt_identity()
        user = db.get_user(user_id)
        
        if user:
            return jsonify({
                'user_id': user[0],
                'username': user[1],
                'email': user[2],
                'created_at': user[5]
            }), 200
        else:
            return jsonify({'message': 'User not found'}), 404
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# FILE MANAGEMENT ROUTES
# ========================================

@app.route('/api/files/upload', methods=['POST'])
@jwt_required()
def upload_file():
    """Upload and encrypt file"""
    try:
        user_id = get_jwt_identity()
        
        if 'file' not in request.files:
            return jsonify({'message': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'message': 'Empty filename'}), 400
        
        # Upload and encrypt
        success, result = file_manager.upload_and_encrypt(file, user_id)
        
        if success:
            file_id = result
            security_logger.log('FILE_UPLOAD', f'User {user_id} uploaded {file.filename}', 'info')
            return jsonify({
                'message': 'File uploaded and encrypted successfully',
                'file_id': file_id
            }), 201
        else:
            return jsonify({'message': result}), 400
            
    except Exception as e:
        security_logger.log('FILE_UPLOAD', f'Error: {str(e)}', 'error')
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/list', methods=['GET'])
@jwt_required()
def list_files():
    """List user's encrypted files"""
    try:
        user_id = get_jwt_identity()
        files = file_manager.get_user_files(user_id)
        
        return jsonify({
            'files': files,
            'count': len(files)
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/download/<file_id>', methods=['GET'])
@jwt_required()
def download_file(file_id):
    """Download and decrypt file"""
    try:
        user_id = get_jwt_identity()
        
        # Get file info
        file_info = file_manager.get_file_info(file_id, user_id)
        
        if not file_info:
            return jsonify({'message': 'File not found or access denied'}), 404
        
        # Decrypt and send file
        encrypted_path, filename = file_info
        success, decrypted_data = file_manager.decrypt_file(encrypted_path, user_id)
        
        if success:
            security_logger.log('FILE_DOWNLOAD', f'User {user_id} downloaded {filename}', 'info')
            
            from io import BytesIO
            return send_file(
                BytesIO(decrypted_data),
                as_attachment=True,
                download_name=filename
            )
        else:
            return jsonify({'message': 'Decryption failed'}), 500
            
    except Exception as e:
        security_logger.log('FILE_DOWNLOAD', f'Error: {str(e)}', 'error')
        return jsonify({'message': str(e)}), 500

@app.route('/api/files/delete/<file_id>', methods=['DELETE'])
@jwt_required()
def delete_file(file_id):
    """Delete encrypted file"""
    try:
        user_id = get_jwt_identity()
        success, message = file_manager.delete_file(file_id, user_id)
        
        if success:
            security_logger.log('FILE_DELETE', f'User {user_id} deleted file {file_id}', 'info')
            return jsonify({'message': message}), 200
        else:
            return jsonify({'message': message}), 400
            
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# DASHBOARD ROUTES
# ========================================

@app.route('/api/dashboard/data', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    """Get dashboard statistics"""
    try:
        user_id = get_jwt_identity()
        
        total_files = db.get_user_file_count(user_id)
        total_size = db.get_user_total_size(user_id)
        login_count = db.get_user_login_count(user_id)
        risk_score = ai_engine.get_current_risk(user_id)
        recent_logs = security_logger.get_recent_logs(user_id, 5)
        
        return jsonify({
            'total_files': total_files,
            'total_size': total_size,
            'login_count': login_count,
            'risk_score': risk_score,
            'recent_logs': recent_logs
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# ACTIVITY LOGS ROUTES
# ========================================

@app.route('/api/logs/activity', methods=['GET'])
@jwt_required()
def get_activity_logs():
    """Get user activity logs"""
    try:
        user_id = get_jwt_identity()
        
        logs = security_logger.get_user_logs(user_id)
        stats = {
            'total_logins': db.get_user_login_count(user_id),
            'total_uploads': db.get_user_upload_count(user_id),
            'total_downloads': db.get_user_download_count(user_id)
        }
        
        return jsonify({
            'logs': logs,
            'stats': stats
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# AI ANALYSIS ROUTES
# ========================================

@app.route('/api/ai/analysis', methods=['GET'])
@jwt_required()
def get_ai_analysis():
    """Get AI threat analysis"""
    try:
        user_id = get_jwt_identity()
        
        risk_factors = ai_engine.get_risk_factors(user_id)
        
        return jsonify({
            'risk_factors': risk_factors
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

@app.route('/api/ai/full-analysis', methods=['POST'])
@jwt_required()
def full_ai_analysis():
    """Run comprehensive AI analysis"""
    try:
        user_id = get_jwt_identity()
        
        risk_score = ai_engine.run_comprehensive_analysis(user_id, request)
        
        security_logger.log('AI_ANALYSIS', f'Comprehensive analysis for user {user_id}: {risk_score}', 'info')
        
        return jsonify({
            'risk_score': risk_score,
            'message': 'Analysis complete'
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# SECURITY ROUTES
# ========================================

@app.route('/api/security/status', methods=['GET'])
@jwt_required()
def get_security_status():
    """Get security system status"""
    try:
        user_id = get_jwt_identity()
        
        return jsonify({
            'encryption_engine': 'ACTIVE',
            'encryption_algorithm': 'AES-256-GCM',
            'biometric_system': 'ARMED',
            'ai_threat_detection': 'MONITORING',
            'threat_level': 'SAFE'
        }), 200
        
    except Exception as e:
        return jsonify({'message': str(e)}), 500

# ========================================
# HEALTH CHECK
# ========================================

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'online',
        'timestamp': datetime.now().isoformat(),
        'version': '1.0.0'
    }), 200

# ========================================
# HOME
# ========================================

@app.route('/', methods=['GET'])
def home():
    return jsonify({
        'name': 'PhantomGuard AI',
        'description': 'Advanced Secure Cloud Storage with AI Threat Detection',
        'version': '1.0.0',
        'endpoints': '/docs'
    }), 200

# ========================================
# MAIN
# ========================================

if __name__ == '__main__':
    print("\n" + "="*60)
    print("🔐 PHANTOMGUARD AI - BACKEND SERVER")
    print("="*60)
    print("[INFO] Flask server starting...")
    print("[INFO] Host: 127.0.0.1")
    print("[INFO] Port: 5000")
    print("[INFO] Debug: False")
    print("="*60 + "\n")
    
    app.run(
        host='127.0.0.1',
        port=5000,
        debug=False,
        use_reloader=False
    )
