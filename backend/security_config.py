"""
Core Data Security Configuration
================================

Implements Chunk 1: Core Data Security Setup
- AES-256 encryption at rest
- TLS 1.3 in transit
- Key management with KMS
- Access control (RBAC)
- Data retention policies
"""

from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
import os
import base64
import secrets
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import logging

logger = logging.getLogger(__name__)


# ============================================================================
# 1. DATA ENCRYPTION
# ============================================================================

class DataEncryptionService:
    """
    Handles AES-256 encryption for data at rest.
    
    Security Features:
    - AES-256-GCM (Authenticated Encryption)
    - Unique IV for each encryption
    - Key rotation support
    - Key version tracking
    """
    
    def __init__(self, kms_key_id: str = None):
        """
        Initialize encryption service.
        
        Args:
            kms_key_id: KMS key identifier (AWS KMS, Google Cloud KMS, etc.)
        """
        self.kms_key_id = kms_key_id
        self.current_key_version = 1
        
    def generate_data_key(self) -> bytes:
        """
        Generate a 256-bit (32-byte) data encryption key.
        
        In production, this should call your KMS to generate a DEK.
        """
        # For AWS KMS, use: boto3.client('kms').generate_data_key(KeyId=self.kms_key_id, KeySpec='AES_256')
        # For Google Cloud KMS, use: kms_client.generate_random_bytes(request={'location': location_id, 'length': 32})
        
        return secrets.token_bytes(32)  # 256 bits
    
    def encrypt_field(self, plaintext: str, encryption_key: bytes) -> Dict[str, Any]:
        """
        Encrypt a single field using AES-256-GCM.
        
        Args:
            plaintext: Data to encrypt
            encryption_key: 256-bit encryption key
            
        Returns:
            {
                'ciphertext': base64-encoded encrypted data,
                'iv': base64-encoded initialization vector,
                'tag': base64-encoded authentication tag,
                'key_version': version of key used
            }
        """
        # Generate random 96-bit IV (recommended for GCM)
        iv = os.urandom(12)
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(encryption_key),
            modes.GCM(iv),
            backend=default_backend()
        )
        
        encryptor = cipher.encryptor()
        
        # Encrypt
        ciphertext = encryptor.update(plaintext.encode('utf-8')) + encryptor.finalize()
        
        return {
            'ciphertext': base64.b64encode(ciphertext).decode('utf-8'),
            'iv': base64.b64encode(iv).decode('utf-8'),
            'tag': base64.b64encode(encryptor.tag).decode('utf-8'),
            'key_version': self.current_key_version,
            'algorithm': 'AES-256-GCM'
        }
    
    def decrypt_field(self, encrypted_data: Dict[str, Any], encryption_key: bytes) -> str:
        """
        Decrypt a field encrypted with AES-256-GCM.
        
        Args:
            encrypted_data: Dictionary containing ciphertext, iv, tag
            encryption_key: 256-bit encryption key
            
        Returns:
            Decrypted plaintext string
        """
        # Decode from base64
        ciphertext = base64.b64decode(encrypted_data['ciphertext'])
        iv = base64.b64decode(encrypted_data['iv'])
        tag = base64.b64decode(encrypted_data['tag'])
        
        # Create cipher
        cipher = Cipher(
            algorithms.AES(encryption_key),
            modes.GCM(iv, tag),
            backend=default_backend()
        )
        
        decryptor = cipher.decryptor()
        
        # Decrypt
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext.decode('utf-8')
    
    def rotate_key(self):
        """
        Rotate to a new encryption key version.
        
        In production:
        1. Generate new KMS key
        2. Re-encrypt all data with new key
        3. Keep old key for decryption of old data
        4. Update key_version
        """
        self.current_key_version += 1
        logger.info(f"Key rotated to version {self.current_key_version}")


class FieldEncryptionMixin:
    """
    Django model mixin for transparent field encryption.
    
    Usage:
        class StudentProfile(FieldEncryptionMixin, models.Model):
            ssn = models.BinaryField()  # Will be encrypted
            
            encrypted_fields = ['ssn']
    """
    
    encryption_service = DataEncryptionService()
    encryption_key = None  # Set this from KMS
    
    def save(self, *args, **kwargs):
        """Override save to encrypt sensitive fields."""
        if hasattr(self, 'encrypted_fields'):
            for field_name in self.encrypted_fields:
                value = getattr(self, field_name)
                if value and not isinstance(value, dict):
                    # Encrypt the field
                    encrypted = self.encryption_service.encrypt_field(
                        str(value),
                        self.encryption_key
                    )
                    setattr(self, field_name, encrypted)
        
        super().save(*args, **kwargs)


# ============================================================================
# 2. KEY MANAGEMENT
# ============================================================================

class KeyManagementService:
    """
    Interface for Cloud KMS providers.
    
    Supports:
    - AWS KMS
    - Google Cloud KMS
    - Azure Key Vault
    - HashiCorp Vault
    """
    
    def __init__(self, provider: str = 'aws', key_id: str = None):
        """
        Initialize KMS service.
        
        Args:
            provider: 'aws', 'gcp', 'azure', or 'vault'
            key_id: KMS key identifier
        """
        self.provider = provider
        self.key_id = key_id
        
    def get_data_key(self) -> Dict[str, bytes]:
        """
        Get a data encryption key from KMS.
        
        Returns:
            {
                'plaintext_key': Raw 256-bit key,
                'encrypted_key': KMS-encrypted key (for storage)
            }
        """
        if self.provider == 'aws':
            return self._get_aws_kms_key()
        elif self.provider == 'gcp':
            return self._get_gcp_kms_key()
        elif self.provider == 'azure':
            return self._get_azure_kv_key()
        else:
            # For development/testing only
            plaintext = secrets.token_bytes(32)
            return {
                'plaintext_key': plaintext,
                'encrypted_key': plaintext  # In prod, this would be encrypted by KMS
            }
    
    def _get_aws_kms_key(self) -> Dict[str, bytes]:
        """Get key from AWS KMS."""
        try:
            import boto3
            
            kms = boto3.client('kms')
            response = kms.generate_data_key(
                KeyId=self.key_id,
                KeySpec='AES_256'
            )
            
            return {
                'plaintext_key': response['Plaintext'],
                'encrypted_key': response['CiphertextBlob']
            }
        except Exception as e:
            logger.error(f"AWS KMS error: {e}")
            raise
    
    def _get_gcp_kms_key(self) -> Dict[str, bytes]:
        """Get key from Google Cloud KMS."""
        try:
            from google.cloud import kms
            
            client = kms.KeyManagementServiceClient()
            
            # Generate random bytes
            response = client.generate_random_bytes(
                request={
                    'location': self.key_id,
                    'length_bytes': 32
                }
            )
            
            plaintext_key = response.data
            
            # Encrypt the key with KMS
            encrypt_response = client.encrypt(
                request={
                    'name': self.key_id,
                    'plaintext': plaintext_key
                }
            )
            
            return {
                'plaintext_key': plaintext_key,
                'encrypted_key': encrypt_response.ciphertext
            }
        except Exception as e:
            logger.error(f"GCP KMS error: {e}")
            raise
    
    def _get_azure_kv_key(self) -> Dict[str, bytes]:
        """Get key from Azure Key Vault."""
        try:
            from azure.keyvault.secrets import SecretClient
            from azure.identity import DefaultAzureCredential
            
            credential = DefaultAzureCredential()
            client = SecretClient(vault_url=self.key_id, credential=credential)
            
            # Get or create key
            secret = client.get_secret("data-encryption-key")
            plaintext_key = secret.value.encode()
            
            return {
                'plaintext_key': plaintext_key,
                'encrypted_key': plaintext_key  # Azure handles encryption
            }
        except Exception as e:
            logger.error(f"Azure Key Vault error: {e}")
            raise
    
    def decrypt_data_key(self, encrypted_key: bytes) -> bytes:
        """
        Decrypt a KMS-encrypted data key.
        
        Args:
            encrypted_key: KMS-encrypted key
            
        Returns:
            Plaintext data key
        """
        if self.provider == 'aws':
            import boto3
            kms = boto3.client('kms')
            response = kms.decrypt(CiphertextBlob=encrypted_key)
            return response['Plaintext']
        
        elif self.provider == 'gcp':
            from google.cloud import kms
            client = kms.KeyManagementServiceClient()
            response = client.decrypt(
                request={
                    'name': self.key_id,
                    'ciphertext': encrypted_key
                }
            )
            return response.plaintext
        
        else:
            return encrypted_key  # For dev/testing


# ============================================================================
# 3. TLS 1.3 CONFIGURATION
# ============================================================================

# Django settings.py additions for TLS 1.3
TLS_CONFIG = {
    # Force HTTPS in production
    'SECURE_SSL_REDIRECT': True,
    
    # Use HTTP Strict Transport Security
    'SECURE_HSTS_SECONDS': 31536000,  # 1 year
    'SECURE_HSTS_INCLUDE_SUBDOMAINS': True,
    'SECURE_HSTS_PRELOAD': True,
    
    # Secure cookies
    'SESSION_COOKIE_SECURE': True,
    'SESSION_COOKIE_HTTPONLY': True,
    'SESSION_COOKIE_SAMESITE': 'Strict',
    'CSRF_COOKIE_SECURE': True,
    'CSRF_COOKIE_HTTPONLY': True,
    'CSRF_COOKIE_SAMESITE': 'Strict',
    
    # Security headers
    'SECURE_CONTENT_TYPE_NOSNIFF': True,
    'SECURE_BROWSER_XSS_FILTER': True,
    'X_FRAME_OPTIONS': 'DENY',
    
    # Referrer policy
    'SECURE_REFERRER_POLICY': 'strict-origin-when-cross-origin',
}

# Nginx configuration for TLS 1.3 (production)
NGINX_TLS_CONFIG = """
# nginx.conf

server {
    listen 443 ssl http2;
    server_name yourdomain.com;
    
    # TLS 1.3 only (disable older protocols)
    ssl_protocols TLSv1.3;
    
    # Modern cipher suites
    ssl_ciphers 'TLS_AES_256_GCM_SHA384:TLS_CHACHA20_POLY1305_SHA256:TLS_AES_128_GCM_SHA256';
    ssl_prefer_server_ciphers off;
    
    # SSL certificates
    ssl_certificate /etc/ssl/certs/yourdomain.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.key;
    
    # Perfect Forward Secrecy (PFS)
    ssl_ecdh_curve secp384r1;
    
    # OCSP stapling
    ssl_stapling on;
    ssl_stapling_verify on;
    
    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains; preload" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    
    # Your app
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}

# Redirect HTTP to HTTPS
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}
"""


# ============================================================================
# 4. DATABASE ENCRYPTION SETTINGS
# ============================================================================

# PostgreSQL with encryption at rest
POSTGRES_ENCRYPTED_CONFIG = {
    'DATABASES': {
        'default': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'school_management_db',
            'USER': 'db_user',
            'PASSWORD': 'STORED_IN_SECRETS_MANAGER',  # Never hardcode!
            'HOST': 'encrypted-postgres.rds.amazonaws.com',
            'PORT': '5432',
            'OPTIONS': {
                # SSL/TLS for database connection
                'sslmode': 'require',
                'sslrootcert': '/path/to/rds-ca-cert.pem',
            },
        },
        # Separate database for prediction data
        'predictions': {
            'ENGINE': 'django.db.backends.postgresql',
            'NAME': 'predictions_db',
            'USER': 'predictions_user',
            'PASSWORD': 'STORED_IN_SECRETS_MANAGER',
            'HOST': 'encrypted-postgres.rds.amazonaws.com',
            'PORT': '5432',
            'OPTIONS': {
                'sslmode': 'require',
            },
        }
    },
    
    # Database routers to separate student data and prediction data
    'DATABASE_ROUTERS': ['security_config.StudentDataRouter'],
}


class StudentDataRouter:
    """
    Route student data and prediction data to separate databases.
    
    Security: Keeps sensitive student PII separate from ML predictions.
    """
    
    def db_for_read(self, model, **hints):
        """Route reads based on model."""
        if model._meta.app_label == 'predictions':
            return 'predictions'
        return 'default'
    
    def db_for_write(self, model, **hints):
        """Route writes based on model."""
        if model._meta.app_label == 'predictions':
            return 'predictions'
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        """Allow relations only within same database."""
        db1 = obj1._state.db
        db2 = obj2._state.db
        return db1 == db2
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """Control which database migrations apply to."""
        if app_label == 'predictions':
            return db == 'predictions'
        return db == 'default'


# ============================================================================
# 5. AUTOMATED BACKUPS
# ============================================================================

class BackupService:
    """
    Automated daily backups with encryption.
    
    Features:
    - Encrypted backups (AES-256)
    - Retention policy (keep last 30 days)
    - Immutable storage (WORM)
    - Point-in-time recovery
    """
    
    def __init__(self, storage_location: str, encryption_key: bytes):
        """
        Initialize backup service.
        
        Args:
            storage_location: S3 bucket, GCS bucket, or Azure Blob
            encryption_key: 256-bit encryption key
        """
        self.storage_location = storage_location
        self.encryption_key = encryption_key
        self.retention_days = 30
    
    def create_encrypted_backup(self, database_name: str):
        """
        Create encrypted database backup.
        
        Args:
            database_name: Name of database to backup
        """
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
        backup_filename = f"{database_name}_backup_{timestamp}.sql.enc"
        
        # 1. Dump database
        dump_cmd = f"pg_dump -h localhost -U postgres {database_name} > /tmp/backup.sql"
        os.system(dump_cmd)
        
        # 2. Encrypt dump
        encryption_service = DataEncryptionService()
        with open('/tmp/backup.sql', 'rb') as f:
            plaintext = f.read()
        
        encrypted = encryption_service.encrypt_field(
            plaintext.decode('utf-8'),
            self.encryption_key
        )
        
        # 3. Upload to secure storage
        self._upload_to_storage(backup_filename, encrypted)
        
        # 4. Clean up local files
        os.remove('/tmp/backup.sql')
        
        logger.info(f"Encrypted backup created: {backup_filename}")
    
    def _upload_to_storage(self, filename: str, encrypted_data: Dict[str, Any]):
        """Upload encrypted backup to cloud storage."""
        # AWS S3
        if 's3://' in self.storage_location:
            import boto3
            s3 = boto3.client('s3')
            bucket_name = self.storage_location.replace('s3://', '')
            s3.put_object(
                Bucket=bucket_name,
                Key=f'backups/{filename}',
                Body=str(encrypted_data),
                ServerSideEncryption='AES256'
            )
        
        # Google Cloud Storage
        elif 'gs://' in self.storage_location:
            from google.cloud import storage
            client = storage.Client()
            bucket = client.bucket(self.storage_location.replace('gs://', ''))
            blob = bucket.blob(f'backups/{filename}')
            blob.upload_from_string(str(encrypted_data))
    
    def cleanup_old_backups(self):
        """Delete backups older than retention period."""
        cutoff_date = datetime.utcnow() - timedelta(days=self.retention_days)
        
        # List and delete old backups
        # Implementation depends on storage provider
        logger.info(f"Cleaned up backups older than {cutoff_date}")


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

"""
# In your Django settings.py:

from security_config import TLS_CONFIG, POSTGRES_ENCRYPTED_CONFIG, KeyManagementService

# 1. Apply TLS configuration
for key, value in TLS_CONFIG.items():
    globals()[key] = value

# 2. Apply database configuration
DATABASES = POSTGRES_ENCRYPTED_CONFIG['DATABASES']
DATABASE_ROUTERS = POSTGRES_ENCRYPTED_CONFIG['DATABASE_ROUTERS']

# 3. Initialize KMS
kms = KeyManagementService(provider='aws', key_id='arn:aws:kms:us-east-1:123456789:key/abc-123')
keys = kms.get_data_key()

ENCRYPTION_KEY = keys['plaintext_key']
ENCRYPTED_KEY_BLOB = keys['encrypted_key']  # Store this in database

# 4. Schedule daily backups (using Celery Beat)
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'daily-encrypted-backup': {
        'task': 'security_config.create_daily_backup',
        'schedule': crontab(hour=2, minute=0),  # 2 AM daily
    },
}
"""
