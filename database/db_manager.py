"""
PhantomGuard AI - Database Manager
Handles all database operations with SQLite
"""

import sqlite3
import os
from datetime import datetime
from typing import Tuple, List, Dict, Optional

class DatabaseManager:
    def __init__(self, db_path='database/phantomguard.db'):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path) or '.', exist_ok=True)
        self.init_database()
    
    def init_database(self):
        """Initialize database with tables"""
        conn = sqlite3.connect(self.db_path)
        c = conn.cursor()
        
        # Users table
        c.execute('''CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            face_encoding TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Files table
        c.execute('''CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            file_id TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            filename TEXT NOT NULL,
            original_filename TEXT NOT NULL,
            filesize INTEGER NOT NULL,
            encrypted_filename TEXT NOT NULL,
            upload_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_accessed TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        # Activity logs table
        c.execute('''CREATE TABLE IF NOT EXISTS activity_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            description TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        # AI risk assessments table
        c.execute('''CREATE TABLE IF NOT EXISTS risk_assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            risk_score INTEGER NOT NULL,
            threat_level TEXT NOT NULL,
            factors TEXT,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        # Security events table
        c.execute('''CREATE TABLE IF NOT EXISTS security_events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            event_type TEXT NOT NULL,
            severity TEXT NOT NULL,
            description TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )''')
        
        # Sessions table
        c.execute('''CREATE TABLE IF NOT EXISTS sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            token TEXT UNIQUE NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )''')
        
        conn.commit()
        conn.close()
        print("[DB] Database initialized successfully")
    
    def get_connection(self):
        """Get database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def execute_query(self, query, params=(), fetch=False, fetch_one=False):
        """Execute a database query"""
        try:
            conn = self.get_connection()
            c = conn.cursor()
            c.execute(query, params)
            
            if fetch:
                result = c.fetchall()
            elif fetch_one:
                result = c.fetchone()
            else:
                conn.commit()
                result = c.lastrowid
            
            conn.close()
            return result
        except Exception as e:
            print(f"[DB ERROR] {str(e)}")
            return None
    
    # USER OPERATIONS
    
    def create_user(self, username: str, email: str, password_hash: str) -> Optional[int]:
        """Create new user"""
        query = '''INSERT INTO users (username, email, password_hash) 
                   VALUES (?, ?, ?)'''
        return self.execute_query(query, (username, email, password_hash))
    
    def get_user(self, user_id: int) -> Optional[Tuple]:
        """Get user by ID"""
        query = 'SELECT * FROM users WHERE id = ?'
        return self.execute_query(query, (user_id,), fetch_one=True)
    
    def get_user_by_email(self, email: str) -> Optional[Tuple]:
        """Get user by email"""
        query = 'SELECT * FROM users WHERE email = ?'
        return self.execute_query(query, (email,), fetch_one=True)
    
    def update_user_face_encoding(self, user_id: int, encoding: str) -> bool:
        """Update user face encoding"""
        query = 'UPDATE users SET face_encoding = ? WHERE id = ?'
        self.execute_query(query, (encoding, user_id))
        return True
    
    # FILE OPERATIONS
    
    def create_file(self, file_id: str, user_id: int, filename: str, 
                   original_filename: str, filesize: int, 
                   encrypted_filename: str) -> bool:
        """Create file record"""
        query = '''INSERT INTO files 
                   (file_id, user_id, filename, original_filename, filesize, encrypted_filename)
                   VALUES (?, ?, ?, ?, ?, ?)'''
        self.execute_query(query, (file_id, user_id, filename, original_filename, 
                                  filesize, encrypted_filename))
        return True
    
    def get_user_files(self, user_id: int) -> List[Dict]:
        """Get all files for user"""
        query = '''SELECT id, file_id, filename, filesize, upload_time 
                   FROM files WHERE user_id = ? ORDER BY upload_time DESC'''
        files = self.execute_query(query, (user_id,), fetch=True)
        
        result = []
        if files:
            for f in files:
                result.append({
                    'id': f[0],
                    'file_id': f[1],
                    'filename': f[2],
                    'filesize': f[3],
                    'upload_time': int(datetime.fromisoformat(f[4]).timestamp())
                })
        return result
    
    def get_file(self, file_id: str, user_id: int) -> Optional[Tuple]:
        """Get file by ID"""
        query = '''SELECT * FROM files WHERE file_id = ? AND user_id = ?'''
        return self.execute_query(query, (file_id, user_id), fetch_one=True)
    
    def delete_file(self, file_id: str) -> bool:
        """Delete file record"""
        query = 'DELETE FROM files WHERE file_id = ?'
        self.execute_query(query, (file_id,))
        return True
    
    def get_user_file_count(self, user_id: int) -> int:
        """Get total file count for user"""
        query = 'SELECT COUNT(*) FROM files WHERE user_id = ?'
        result = self.execute_query(query, (user_id,), fetch_one=True)
        return result[0] if result else 0
    
    def get_user_total_size(self, user_id: int) -> int:
        """Get total storage size for user"""
        query = 'SELECT SUM(filesize) FROM files WHERE user_id = ?'
        result = self.execute_query(query, (user_id,), fetch_one=True)
        return result[0] if result and result[0] else 0
    
    # ACTIVITY LOG OPERATIONS
    
    def log_activity(self, user_id: int, action: str, description: str, ip_address: str = None) -> bool:
        """Log user activity"""
        query = '''INSERT INTO activity_logs (user_id, action, description, ip_address)
                   VALUES (?, ?, ?, ?)'''
        self.execute_query(query, (user_id, action, description, ip_address))
        return True
    
    def get_user_activities(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get user's recent activities"""
        query = '''SELECT action, description, timestamp FROM activity_logs 
                   WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?'''
        activities = self.execute_query(query, (user_id, limit), fetch=True)
        
        result = []
        if activities:
            for a in activities:
                result.append({
                    'action': a[0],
                    'description': a[1],
                    'timestamp': int(datetime.fromisoformat(a[2]).timestamp())
                })
        return result
    
    def get_user_login_count(self, user_id: int) -> int:
        """Get user login count"""
        query = 'SELECT COUNT(*) FROM activity_logs WHERE user_id = ? AND action = ?'
        result = self.execute_query(query, (user_id, 'LOGIN'), fetch_one=True)
        return result[0] if result else 0
    
    def get_user_upload_count(self, user_id: int) -> int:
        """Get user upload count"""
        query = 'SELECT COUNT(*) FROM activity_logs WHERE user_id = ? AND action = ?'
        result = self.execute_query(query, (user_id, 'FILE_UPLOAD'), fetch_one=True)
        return result[0] if result else 0
    
    def get_user_download_count(self, user_id: int) -> int:
        """Get user download count"""
        query = 'SELECT COUNT(*) FROM activity_logs WHERE user_id = ? AND action = ?'
        result = self.execute_query(query, (user_id, 'FILE_DOWNLOAD'), fetch_one=True)
        return result[0] if result else 0
    
    # RISK ASSESSMENT OPERATIONS
    
    def save_risk_assessment(self, user_id: int, risk_score: int, threat_level: str, factors: str) -> bool:
        """Save AI risk assessment"""
        query = '''INSERT INTO risk_assessments (user_id, risk_score, threat_level, factors)
                   VALUES (?, ?, ?, ?)'''
        self.execute_query(query, (user_id, risk_score, threat_level, factors))
        return True
    
    def get_latest_risk_assessment(self, user_id: int) -> Optional[Tuple]:
        """Get latest risk assessment"""
        query = '''SELECT risk_score, threat_level FROM risk_assessments 
                   WHERE user_id = ? ORDER BY timestamp DESC LIMIT 1'''
        return self.execute_query(query, (user_id,), fetch_one=True)
    
    # SECURITY EVENT OPERATIONS
    
    def log_security_event(self, event_type: str, severity: str, description: str, user_id: int = None) -> bool:
        """Log security event"""
        query = '''INSERT INTO security_events (user_id, event_type, severity, description)
                   VALUES (?, ?, ?, ?)'''
        self.execute_query(query, (user_id, event_type, severity, description))
        return True
    
    # SESSION OPERATIONS
    
    def create_session(self, user_id: int, token: str, expires_in_hours: int = 2) -> bool:
        """Create session"""
        from datetime import timedelta
        query = '''INSERT INTO sessions (user_id, token, expires_at)
                   VALUES (?, ?, datetime('now', '+' || ? || ' hours'))'''
        self.execute_query(query, (user_id, token, expires_in_hours))
        return True
