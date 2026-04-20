"""
PhantomGuard AI - File Manager Module
Handles file upload, storage, encryption, and download
"""

import os
import uuid
from datetime import datetime
from typing import Tuple, List, Dict, Optional
from werkzeug.utils import secure_filename
from security.encryption import EncryptionManager
from database.db_manager import DatabaseManager

class FileManager:
    def __init__(self, db: DatabaseManager, storage_path: str):
        self.db = db
        self.storage_path = storage_path
        self.encryption = EncryptionManager()
        self.allowed_extensions = {'txt', 'pdf', 'png', 'jpg', 'jpeg', 'gif', 'doc', 
                                   'docx', 'xls', 'xlsx', 'zip', 'rar', 'csv', 'json',
                                   'mp3', 'mp4', 'avi', 'mov'}
        self.max_file_size = 500 * 1024 * 1024  # 500 MB
    
    def is_allowed_file(self, filename: str) -> bool:
        """Check if file type is allowed"""
        return '.' in filename and filename.rsplit('.', 1)[1].lower() in self.allowed_extensions
    
    def generate_file_id(self) -> str:
        """Generate unique file ID"""
        return str(uuid.uuid4())
    
    def upload_and_encrypt(self, file, user_id: int) -> Tuple[bool, str]:
        """Upload file and encrypt it"""
        try:
            # Validate filename
            filename = secure_filename(file.filename)
            if not filename or not self.is_allowed_file(filename):
                return False, f"File type not allowed. Allowed: {', '.join(self.allowed_extensions)}"
            
            # Read file data
            file_data = file.read()
            
            # Check file size
            if len(file_data) > self.max_file_size:
                return False, f"File too large. Max size: 500MB"
            
            # Encrypt file
            success, encrypted_data = self.encryption.encrypt_file(file_data, user_id)
            if not success:
                return False, "Encryption failed"
            
            # Generate file ID
            file_id = self.generate_file_id()
            
            # Create encrypted filename
            file_extension = filename.rsplit('.', 1)[1] if '.' in filename else 'enc'
            encrypted_filename = f"{file_id}.{file_extension}.enc"
            encrypted_path = os.path.join(self.storage_path, encrypted_filename)
            
            # Save encrypted file
            os.makedirs(self.storage_path, exist_ok=True)
            with open(encrypted_path, 'wb') as f:
                f.write(encrypted_data)
            
            # Create sanitized filename for display (hide real filename)
            sanitized_filename = f"{file_id}_{filename}"
            
            # Store in database
            self.db.create_file(
                file_id=file_id,
                user_id=user_id,
                filename=sanitized_filename,
                original_filename=filename,
                filesize=len(file_data),
                encrypted_filename=encrypted_filename
            )
            
            # Log activity
            self.db.log_activity(user_id, 'FILE_UPLOAD', f'Uploaded: {filename}')
            
            print(f"[FILE] Successfully uploaded and encrypted: {filename} (ID: {file_id})")
            return True, file_id
        
        except Exception as e:
            print(f"[FILE ERROR] Upload failed: {str(e)}")
            return False, str(e)
    
    def get_user_files(self, user_id: int) -> List[Dict]:
        """Get list of user's files"""
        try:
            return self.db.get_user_files(user_id)
        except Exception as e:
            print(f"[FILE ERROR] Get files failed: {str(e)}")
            return []
    
    def get_file_info(self, file_id: str, user_id: int) -> Optional[Tuple]:
        """Get file information"""
        try:
            file_record = self.db.get_file(file_id, user_id)
            if file_record:
                # file_record[5] is encrypted_filename
                encrypted_path = os.path.join(self.storage_path, file_record[5])
                original_filename = file_record[4]
                return encrypted_path, original_filename
            return None
        except Exception as e:
            print(f"[FILE ERROR] Get file info failed: {str(e)}")
            return None
    
    def decrypt_file(self, encrypted_path: str, user_id: int) -> Tuple[bool, bytes]:
        """Decrypt file"""
        try:
            # Read encrypted file
            with open(encrypted_path, 'rb') as f:
                encrypted_data = f.read()
            
            # Decrypt
            success, decrypted_data = self.encryption.decrypt_file(encrypted_data, user_id)
            
            if success:
                print(f"[FILE] File decrypted successfully")
                return True, decrypted_data
            else:
                return False, b''
        
        except Exception as e:
            print(f"[FILE ERROR] Decryption failed: {str(e)}")
            return False, b''
    
    def delete_file(self, file_id: str, user_id: int) -> Tuple[bool, str]:
        """Delete file"""
        try:
            file_info = self.get_file_info(file_id, user_id)
            if not file_info:
                return False, "File not found or access denied"
            
            encrypted_path, _ = file_info
            
            # Delete physical file
            if os.path.exists(encrypted_path):
                os.remove(encrypted_path)
            
            # Delete database record
            self.db.delete_file(file_id)
            
            # Log activity
            self.db.log_activity(user_id, 'FILE_DELETE', f'Deleted: {file_id}')
            
            print(f"[FILE] File deleted: {file_id}")
            return True, "File deleted successfully"
        
        except Exception as e:
            print(f"[FILE ERROR] Delete failed: {str(e)}")
            return False, str(e)
