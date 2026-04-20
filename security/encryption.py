"""
PhantomGuard AI - Encryption Module
AES-256-GCM encryption for secure file storage
"""

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.backends import default_backend
import os
import base64
from typing import Tuple

class EncryptionManager:
    def __init__(self):
        self.algorithm = 'AES-256-GCM'
        self.key_length = 32  # 256 bits
        self.nonce_length = 12  # 96 bits for GCM
        self.salt_length = 16
        self.iterations = 480000  # PBKDF2 iterations
    
    def derive_key(self, password: str, salt: bytes = None) -> Tuple[bytes, bytes]:
        """Derive encryption key from password using PBKDF2"""
        if salt is None:
            salt = os.urandom(self.salt_length)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=self.key_length,
            salt=salt,
            iterations=self.iterations,
            backend=default_backend()
        )
        
        key = kdf.derive(password.encode())
        return key, salt
    
    def encrypt_file(self, file_data: bytes, user_id: int) -> Tuple[bool, bytes]:
        """Encrypt file data using AES-256-GCM"""
        try:
            # Generate key from user ID
            password = f"phantomguard_{user_id}"
            key, salt = self.derive_key(password)
            
            # Generate nonce
            nonce = os.urandom(self.nonce_length)
            
            # Create cipher
            cipher = AESGCM(key)
            
            # Encrypt
            ciphertext = cipher.encrypt(nonce, file_data, None)
            
            # Format: salt + nonce + ciphertext
            encrypted_data = salt + nonce + ciphertext
            
            print(f"[ENCRYPT] File encrypted | Size: {len(file_data)} → {len(encrypted_data)} bytes")
            return True, encrypted_data
        
        except Exception as e:
            print(f"[ENCRYPT ERROR] {str(e)}")
            return False, b''
    
    def decrypt_file(self, encrypted_data: bytes, user_id: int) -> Tuple[bool, bytes]:
        """Decrypt file data using AES-256-GCM"""
        try:
            # Extract components
            salt = encrypted_data[:self.salt_length]
            nonce = encrypted_data[self.salt_length:self.salt_length + self.nonce_length]
            ciphertext = encrypted_data[self.salt_length + self.nonce_length:]
            
            # Derive key
            password = f"phantomguard_{user_id}"
            key, _ = self.derive_key(password, salt)
            
            # Create cipher
            cipher = AESGCM(key)
            
            # Decrypt
            plaintext = cipher.decrypt(nonce, ciphertext, None)
            
            print(f"[DECRYPT] File decrypted | Size: {len(ciphertext)} → {len(plaintext)} bytes")
            return True, plaintext
        
        except Exception as e:
            print(f"[DECRYPT ERROR] {str(e)}")
            return False, b''
    
    def get_cipher_info(self) -> dict:
        """Get encryption cipher information"""
        return {
            'algorithm': self.algorithm,
            'key_size': self.key_length * 8,
            'nonce_size': self.nonce_length * 8,
            'mode': 'GCM',
            'kdf': 'PBKDF2-SHA256',
            'iterations': self.iterations
        }
