"""
PhantomGuard AI - Security Logger Module
Logging system for security events, activities, and monitoring
"""

import json
from datetime import datetime
from typing import List, Dict
from database.db_manager import DatabaseManager

class SecurityLogger:
    def __init__(self):
        self.db = None
        self.log_file = 'storage/logs/security.log'
        self.init_log_file()
    
    def init_log_file(self):
        """Initialize log file"""
        import os
        os.makedirs('storage/logs', exist_ok=True)
    
    def set_db(self, db: DatabaseManager):
        """Set database reference"""
        self.db = db
    
    def log(self, event_type: str, message: str, severity: str = 'info', user_id: int = None):
        """Log security event"""
        try:
            timestamp = datetime.now().isoformat()
            
            # Log to file
            log_entry = f"[{timestamp}] [{event_type}] [{severity.upper()}] {message}\n"
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
            
            # Log to database
            if self.db and user_id:
                self.db.log_activity(user_id, event_type, message, None)
            
            # Color-coded console output
            colors = {
                'info': '\033[94m',      # Blue
                'success': '\033[92m',   # Green
                'warning': '\033[93m',   # Yellow
                'error': '\033[91m',     # Red
                'reset': '\033[0m'
            }
            
            color = colors.get(severity.lower(), colors['info'])
            print(f"{color}{log_entry.strip()}{colors['reset']}")
        
        except Exception as e:
            print(f"[LOGGER ERROR] {str(e)}")
    
    def log_user_activity(self, user_id: int, action: str, description: str, ip_address: str = None):
        """Log user activity"""
        try:
            if self.db:
                self.db.log_activity(user_id, action, description, ip_address)
            
            timestamp = datetime.now().isoformat()
            log_entry = f"[{timestamp}] [ACTIVITY] [USER:{user_id}] {action}: {description}\n"
            
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
        
        except Exception as e:
            print(f"[LOGGER ERROR] {str(e)}")
    
    def log_security_event(self, event_type: str, severity: str, description: str, user_id: int = None):
        """Log security event"""
        try:
            if self.db:
                self.db.log_security_event(event_type, severity, description, user_id)
            
            timestamp = datetime.now().isoformat()
            log_entry = f"[{timestamp}] [SECURITY] [{event_type}] [{severity.upper()}] {description}\n"
            
            with open(self.log_file, 'a') as f:
                f.write(log_entry)
            
            print(log_entry.strip())
        
        except Exception as e:
            print(f"[LOGGER ERROR] {str(e)}")
    
    def get_recent_logs(self, user_id: int = None, limit: int = 10) -> List[Dict]:
        """Get recent logs"""
        try:
            lines = []
            with open(self.log_file, 'r') as f:
                all_lines = f.readlines()
                lines = all_lines[-limit:]
            
            logs = []
            for line in lines:
                if '[ACTIVITY]' in line or '[SECURITY]' in line:
                    # Parse log line
                    parts = line.strip().split('] [')
                    if len(parts) >= 3:
                        level = parts[1].split(':')[0] if ':' in parts[1] else 'INFO'
                        message = '] ['.join(parts[2:])
                        
                        logs.append({
                            'level': level,
                            'message': message
                        })
            
            return logs
        
        except Exception as e:
            print(f"[LOGGER ERROR] {str(e)}")
            return []
    
    def get_user_logs(self, user_id: int, limit: int = 50) -> List[Dict]:
        """Get user activity logs"""
        try:
            if self.db:
                activities = self.db.get_user_activities(user_id, limit)
                return [
                    {
                        'action': a['action'],
                        'description': a['description'],
                        'timestamp': a['timestamp']
                    }
                    for a in activities
                ]
            return []
        
        except Exception as e:
            print(f"[LOGGER ERROR] {str(e)}")
            return []
    
    def export_logs(self, filename: str) -> bool:
        """Export logs to file"""
        try:
            with open(self.log_file, 'r') as source:
                with open(filename, 'w') as dest:
                    dest.write(source.read())
            
            print(f"[LOGGER] Logs exported to {filename}")
            return True
        
        except Exception as e:
            print(f"[LOGGER ERROR] Export failed: {str(e)}")
            return False
    
    def rotate_logs(self):
        """Rotate log file"""
        import os
        try:
            if os.path.getsize(self.log_file) > 10 * 1024 * 1024:  # 10 MB
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                backup = f"storage/logs/security_{timestamp}.log"
                os.rename(self.log_file, backup)
                print(f"[LOGGER] Log rotated to {backup}")
        
        except Exception as e:
            print(f"[LOGGER ERROR] Rotation failed: {str(e)}")
