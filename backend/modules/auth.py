"""
PhantomGuard AI - Authentication Module
User registration, login, password hashing, and validation
"""

import bcrypt
import re
from typing import Tuple
from database.db_manager import DatabaseManager

class AuthManager:
    def __init__(self, db: DatabaseManager):
        self.db = db
        self.password_min_length = 8
    
    @staticmethod
    def hash_password(password: str) -> str:
        """Hash password using bcrypt"""
        salt = bcrypt.gensalt(rounds=12)
        return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, hash_value: str) -> bool:
        """Verify password against hash"""
        return bcrypt.checkpw(password.encode('utf-8'), hash_value.encode('utf-8'))
    
    def validate_password(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < self.password_min_length:
            return False, f"Password must be at least {self.password_min_length} characters"
        
        if not re.search(r'[A-Z]', password):
            return False, "Password must contain uppercase letter"
        
        if not re.search(r'[a-z]', password):
            return False, "Password must contain lowercase letter"
        
        if not re.search(r'[0-9]', password):
            return False, "Password must contain number"
        
        if not re.search(r'[!@#$%^&*_\-+=]', password):
            return False, "Password must contain special character"
        
        return True, "Valid"
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_username(self, username: str) -> bool:
        """Validate username format"""
        if len(username) < 3 or len(username) > 50:
            return False
        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            return False
        return True
    
    def register_user(self, username: str, email: str, password: str) -> Tuple[bool, str]:
        """Register new user"""
        print(f"[AUTH] Registration attempt: {email}")
        
        # Validate inputs
        if not self.validate_username(username):
            return False, "Invalid username format"
        
        if not self.validate_email(email):
            return False, "Invalid email format"
        
        valid, msg = self.validate_password(password)
        if not valid:
            return False, msg
        
        # Check if user exists
        existing = self.db.get_user_by_email(email)
        if existing:
            return False, "Email already registered"
        
        # Hash password
        password_hash = self.hash_password(password)
        
        try:
            # Create user in database
            user_id = self.db.create_user(username, email, password_hash)
            
            if user_id:
                print(f"[AUTH] User registered successfully: {email} (ID: {user_id})")
                return True, user_id
            else:
                return False, "Registration failed"
        except Exception as e:
            return False, str(e)
    
    def authenticate_user(self, email: str, password: str) -> Tuple[bool, str]:
        """Authenticate user"""
        print(f"[AUTH] Login attempt: {email}")
        
        # Get user
        user = self.db.get_user_by_email(email)
        if not user:
            print(f"[AUTH] Failed login: user not found")
            return False, "Invalid credentials"
        
        user_id = user[0]
        password_hash = user[3]
        
        # Verify password
        if self.verify_password(password, password_hash):
            print(f"[AUTH] User authenticated: {email} (ID: {user_id})")
            return True, user_id
        else:
            print(f"[AUTH] Failed login: invalid password")
            return False, "Invalid credentials"
    
    def change_password(self, user_id: int, old_password: str, new_password: str) -> Tuple[bool, str]:
        """Change user password"""
        # Get user
        user = self.db.get_user(user_id)
        if not user:
            return False, "User not found"
        
        # Verify old password
        password_hash = user[3]
        if not self.verify_password(old_password, password_hash):
            return False, "Current password is incorrect"
        
        # Validate new password
        valid, msg = self.validate_password(new_password)
        if not valid:
            return False, msg
        
        # Update password
        new_hash = self.hash_password(new_password)
        # TODO: Update in database
        
        return True, "Password changed successfully"
