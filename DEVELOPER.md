# PhantomGuard AI - Developer Documentation

## 📖 Complete Developer Guide

This document provides in-depth technical information for developers working on PhantomGuard AI.

---

## 🏛️ Architecture Overview

### Three-Tier Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                         │
│              (Frontend - HTML/CSS/JavaScript)                │
│  - Login/Registration Interface                              │
│  - Dashboard Control Center                                  │
│  - File Manager                                              │
│  - Security Monitoring                                       │
└──────────────────────────┬──────────────────────────────────┘
                           │ REST API (JSON)
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                   BUSINESS LOGIC LAYER                       │
│                  (Backend - Flask/Python)                    │
│  - Authentication Manager                                    │
│  - File Manager & Encryption                                │
│  - AI Threat Detection Engine                               │
│  - Security Event Logging                                   │
└──────────────────────────┬──────────────────────────────────┘
                           │ SQL Queries
                           │
┌──────────────────────────┴──────────────────────────────────┐
│                    DATA ACCESS LAYER                         │
│                  (SQLite Database)                           │
│  - Users Table                                               │
│  - Files Table                                               │
│  - Activity Logs                                             │
│  - Risk Assessments                                          │
└─────────────────────────────────────────────────────────────┘
```

---

## 🔐 Encryption Flow

### File Upload Encryption

```
File Input
    ↓
File Read (Binary)
    ↓
Generate PBKDF2 Key from User ID
    ↓
Generate Random Nonce (96 bits)
    ↓
AES-256-GCM Encryption
    ↓
Combine: [Salt] + [Nonce] + [Ciphertext]
    ↓
Save to Storage
    ↓
Record in Database
```

### File Download Decryption

```
Encrypted File from Storage
    ↓
Extract Components: Salt | Nonce | Ciphertext
    ↓
Derive Key using PBKDF2 + Salt
    ↓
AES-256-GCM Decryption
    ↓
Plaintext Binary
    ↓
Stream to Browser
```

---

## 🤖 AI Engine Algorithm

### Anomaly Detection Process

1. **Feature Extraction**
   - Login hour (0-23)
   - Day of week (0-6)
   - Recent login frequency
   - File activity count
   - User tenure (days)
   - Device fingerprint (hashed IP)
   - Browser identification
   - Time since last login

2. **Isolation Forest Training**
   - Train on 3 normal behavioral patterns
   - Detect deviation from norm
   - Output: Normal (+1) or Anomaly (-1)

3. **Risk Scoring**
   - Base score: 20
   - Behavioral factors: +10-20
   - Temporal factors: +10-15
   - Anomaly detection: +20
   - Final range: 0-100

4. **Threat Level Classification**
   - SAFE (0-30): Green - Allow access
   - LOW (31-50): Blue - Monitor
   - MEDIUM (51-70): Yellow - Request verification
   - HIGH (71-85): Orange - Require MFA
   - CRITICAL (86-100): Red - Block access

---

## 🔑 Key Technical Decisions

### Why AES-256-GCM?

| Factor | Reason |
|--------|--------|
| **Algorithm** | NIST-approved, military-grade |
| **Key Size** | 256-bit provides quantum resistance |
| **Mode** | GCM provides both encryption + authentication |
| **Performance** | Hardware acceleration support (AES-NI) |
| **Standard** | FIPS 140-2 compliant |

### Why PBKDF2?

- **V1**: MD5 (deprecated - fast but weak)
- **V2**: PBKDF2 ← **Current**
- **V3**: Argon2 (slower, more memory)
- **V4**: Scrypt (better but less common)

**Chosen**: PBKDF2-SHA256 with 480,000 iterations (NIST recommendation)

### Why Isolation Forest?

| Algorithm | Pros | Cons |
|-----------|------|------|
| K-Means | Fast | Requires clusters |
| Local Outlier Factor | Unsupervised | Computationally intensive |
| **Isolation Forest** | **Fast, accurate** | **No cons** |
| One-Class SVM | Accurate | Slow with high dimensions |

---

## 📊 Database Design Decisions

### User Password Storage

```python
# WRONG (never do this):
users.password = "admin@123"  # Plaintext - CRITICAL!

# WRONG (MD5):
users.password = md5("admin@123")  # Fast but broken

# RIGHT (bcrypt):
import bcrypt
hash = bcrypt.hashpw(b"admin@123", bcrypt.gensalt(rounds=12))
users.password = hash  # Unique salt per password, 12 rounds
```

### File ID Strategy

```
Approach 1: Sequential (1, 2, 3...)
  ✗ Guessable - security risk
  ✗ Reveals total file count

Approach 2: Hash-based (SHA256(filename+id))
  ✓ Deterministic
  ✗ Same filename = same ID
  ✗ Privacy concern

Approach 3: UUID4 (current)
  ✓ Globally unique
  ✓ Non-guessable
  ✓ Cryptographically random
  ✓ Industry standard
```

---

## 🧪 Code Examples

### Adding New API Endpoint

```python
# In backend/app.py

@app.route('/api/custom/endpoint', methods=['GET', 'POST'])
@jwt_required()  # Requires authentication
def custom_endpoint():
    """
    Custom endpoint documentation
    
    Returns:
        JSON response
    """
    try:
        user_id = get_jwt_identity()
        
        # Your logic here
        result = perform_operation(user_id)
        
        # Log activity
        security_logger.log('CUSTOM_ACTION', f'Operation completed', 'info', user_id)
        
        return jsonify({
            'success': True,
            'data': result
        }), 200
        
    except Exception as e:
        security_logger.log('CUSTOM_ERROR', str(e), 'error', user_id)
        return jsonify({'error': str(e)}), 500
```

### Implementing File Encryption

```python
# In security/encryption.py

def encrypt_sensitive_data(plaintext: str, user_id: int) -> str:
    """
    Encrypt a string for user
    
    Args:
        plaintext: String to encrypt
        user_id: User identifier for key derivation
        
    Returns:
        Base64-encoded encrypted data
    """
    # Convert to bytes
    plaintext_bytes = plaintext.encode('utf-8')
    
    # Encrypt
    success, encrypted = self.encryption.encrypt_file(plaintext_bytes, user_id)
    
    # Encode for storage
    return base64.b64encode(encrypted).decode('utf-8')
```

### Adding Risk Factor

```python
# In ai_engine/ai_engine.py

def assess_login_risk(self, user_id: int, request) -> int:
    # ... existing code ...
    
    # NEW: Add geolocation check
    user_location = self.get_user_location(request.remote_addr)
    normal_location = self.get_user_normal_location(user_id)
    
    if not self.is_nearby(user_location, normal_location):
        risk_score += 25  # High risk for different location
        security_logger.log('GEOLOC', f'Login from new location', 'warning', user_id)
    
    return risk_score
```

---

## 🔍 Testing Strategy

### Unit Tests

```python
# tests/test_encryption.py

import unittest
from security.encryption import EncryptionManager

class TestEncryption(unittest.TestCase):
    def setUp(self):
        self.em = EncryptionManager()
    
    def test_encrypt_decrypt_roundtrip(self):
        """Test encryption/decryption cycle"""
        original = b"Hello, World!"
        user_id = 123
        
        # Encrypt
        success, encrypted = self.em.encrypt_file(original, user_id)
        self.assertTrue(success)
        self.assertNotEqual(original, encrypted)
        
        # Decrypt
        success, decrypted = self.em.decrypt_file(encrypted, user_id)
        self.assertTrue(success)
        self.assertEqual(original, decrypted)
```

### Integration Tests

```python
# tests/test_api.py

import unittest
from backend.app import app

class TestAPI(unittest.TestCase):
    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
    
    def test_login_flow(self):
        """Test complete login flow"""
        # Register
        reg_response = self.app.post('/api/auth/register', json={
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'Test@12345'
        })
        self.assertEqual(reg_response.status_code, 201)
        
        # Login
        login_response = self.app.post('/api/auth/login', json={
            'email': 'test@example.com',
            'password': 'Test@12345'
        })
        self.assertEqual(login_response.status_code, 200)
        self.assertIn('token', login_response.json)
```

---

## 🚀 Performance Optimization

### Database Queries

```python
# SLOW: N+1 query problem
users = db.get_all_users()
for user in users:
    files = db.get_user_files(user.id)  # Query in loop!

# FAST: Single query with join
files = db.execute("""
    SELECT f.* FROM files f
    JOIN users u ON f.user_id = u.id
    WHERE u.created_at > ?
""", (recent_date,), fetch=True)
```

### Encryption Optimization

```python
# SLOW: Process entire file in memory
file_data = open('large_file.bin', 'rb').read()  # All in RAM
encrypt_file(file_data)

# FAST: Stream processing
def stream_encrypt(filepath, user_id, chunk_size=1024*1024):
    """Encrypt large file in chunks"""
    with open(filepath, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            yield encrypt_chunk(chunk, user_id)
```

---

## 🔒 Security Hardening

### SQL Injection Prevention

```python
# VULNERABLE:
query = f"SELECT * FROM users WHERE email = '{email}'"

# SAFE (parameterized):
query = "SELECT * FROM users WHERE email = ?"
cursor.execute(query, (email,))
```

### XSS Prevention

```python
# VULNERABLE:
return f"<p>Welcome {username}</p>"  # Username could have <script>

# SAFE (sanitize):
from html import escape
return f"<p>Welcome {escape(username)}</p>"
```

### CSRF Prevention

```python
# Add CSRF token to forms
from flask_wtf.csrf import generate_csrf

@app.before_request
def add_csrf():
    g.csrf_token = generate_csrf()
```

---

## 🔄 Deployment Checklist

### Pre-Production

- [ ] Change all default secrets
- [ ] Enable HTTPS/SSL
- [ ] Set up database backups
- [ ] Configure logging
- [ ] Set rate limits
- [ ] Enable CORS for production domain only
- [ ] Review all error messages
- [ ] Enable security headers
- [ ] Set up monitoring

### Production

- [ ] Use Gunicorn/Waitress (not Flask dev server)
- [ ] Use Nginx/Apache reverse proxy
- [ ] Enable GZIP compression
- [ ] Set up CDN for static files
- [ ] Configure firewall rules
- [ ] Set up DDoS protection
- [ ] Enable Web Application Firewall
- [ ] Regular security audits
- [ ] Automated backups

---

## 📚 Learning Path

### Beginner
1. Understand REST APIs
2. Learn Flask basics
3. Study database design
4. Review encryption fundamentals

### Intermediate
5. Implement authentication
6. Study ML anomaly detection
7. Learn security best practices
8. Understand password hashing

### Advanced
9. Implement distributed encryption
10. Study advanced ML techniques
11. Learn zero-knowledge proofs
12. Study homomorphic encryption

---

## 🎓 Further Reading

- **Cryptography**: "Cryptography Engineering" - Ferguson, Schneier, Kohno
- **Security**: "The Web Application Hacker's Handbook" - Stuttard, Pinto
- **ML**: "Hands-On Machine Learning" - Aurélien Géron
- **Database**: "Database Design Manual" - Matthew Norman

---

## 🤝 Contributing

### Code Style

```python
# Use type hints
def process_file(file_data: bytes, user_id: int) -> Tuple[bool, str]:
    pass

# Use docstrings
def authenticate(email: str, password: str) -> bool:
    """
    Authenticate user credentials.
    
    Args:
        email: User email address
        password: User password (plaintext)
        
    Returns:
        True if authentication successful, False otherwise
        
    Raises:
        ValueError: If email format invalid
    """
    pass

# Use meaningful variable names
correct = process_user_authentication(credentials)
# Instead of:
correct = proc_ua(c)
```

---

## 📞 Technical Support

For technical issues or questions:

1. Check error logs
2. Review code comments
3. Consult documentation
4. Test in isolation
5. Review git history

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Maintainer**: PhantomGuard AI Development Team  

---

🔐 **Build Secure Every Day** 🔐
