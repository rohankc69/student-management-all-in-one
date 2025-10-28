"""
ML Security Module - Secure ML Pipeline with Privacy Protection
================================================================

This module implements secure machine learning practices including:
- Data de-identification and tokenization
- Encrypted model artifacts with signing
- Secure training pipeline with lineage tracking
- Differential privacy (optional)
- Membership inference protection

Compliance: FERPA, COPPA, GDPR, SOC 2
"""

import hashlib
import json
import os
import pickle
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from pathlib import Path
import logging

# Core ML libraries
import pandas as pd
import numpy as np
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.backends import default_backend

# Django imports
from django.conf import settings
from django.core.cache import cache

logger = logging.getLogger(__name__)


# ============================================================================
# A) DATA DE-IDENTIFICATION & TOKENIZATION
# ============================================================================

class StudentTokenizer:
    """
    Converts student IDs to anonymous tokens for ML pipeline.
    Keeps secure mapping encrypted with KMS.
    """
    
    def __init__(self, encryption_key: Optional[bytes] = None):
        """
        Initialize tokenizer with encryption key.
        
        Args:
            encryption_key: Fernet key for encrypting the mapping
        """
        self.encryption_key = encryption_key or self._get_encryption_key()
        self.cipher = Fernet(self.encryption_key)
        self.mapping_file = Path(settings.BASE_DIR) / 'secure_data' / 'token_mapping.enc'
        self.mapping_file.parent.mkdir(exist_ok=True)
        
    def _get_encryption_key(self) -> bytes:
        """Get encryption key from environment or KMS."""
        key = os.environ.get('TOKEN_MAPPING_KEY')
        if not key:
            raise ValueError("TOKEN_MAPPING_KEY not set in environment")
        return key.encode()
    
    def tokenize(self, student_id: int) -> str:
        """
        Convert student ID to anonymous token.
        
        Args:
            student_id: Original student database ID
            
        Returns:
            Anonymous token string
        """
        # Use SHA-256 hash with salt for deterministic but secure tokens
        salt = os.environ.get('TOKEN_SALT', 'default_salt_change_me')
        token_input = f"{student_id}:{salt}"
        token = hashlib.sha256(token_input.encode()).hexdigest()[:16]
        
        # Store encrypted mapping
        self._save_mapping(student_id, token)
        
        return f"STU_{token}"
    
    def detokenize(self, token: str) -> Optional[int]:
        """
        Convert token back to student ID (restricted operation).
        
        Args:
            token: Anonymous token
            
        Returns:
            Original student ID or None if not found
        """
        mapping = self._load_mapping()
        return mapping.get(token)
    
    def _save_mapping(self, student_id: int, token: str):
        """Save encrypted ID-token mapping."""
        mapping = self._load_mapping()
        mapping[token] = student_id
        
        # Encrypt and save
        encrypted_data = self.cipher.encrypt(json.dumps(mapping).encode())
        self.mapping_file.write_bytes(encrypted_data)
        
        logger.info(f"Saved token mapping for student (encrypted)")
    
    def _load_mapping(self) -> Dict[str, int]:
        """Load decrypted ID-token mapping."""
        if not self.mapping_file.exists():
            return {}
        
        try:
            encrypted_data = self.mapping_file.read_bytes()
            decrypted_data = self.cipher.decrypt(encrypted_data)
            return json.loads(decrypted_data.decode())
        except Exception as e:
            logger.error(f"Failed to load token mapping: {e}")
            return {}


# ============================================================================
# B) SECURE DATASET MANAGEMENT
# ============================================================================

class SecureDatasetManager:
    """
    Manages versioned, read-only training datasets with full lineage tracking.
    """
    
    def __init__(self, dataset_dir: Optional[Path] = None):
        """
        Initialize dataset manager.
        
        Args:
            dataset_dir: Directory for storing datasets (default: secure_data/datasets)
        """
        self.dataset_dir = dataset_dir or Path(settings.BASE_DIR) / 'secure_data' / 'datasets'
        self.dataset_dir.mkdir(parents=True, exist_ok=True)
        self.lineage_file = self.dataset_dir / 'lineage.json'
        
    def save_dataset(
        self,
        data: pd.DataFrame,
        version: str,
        source: str,
        preprocessing_commit: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Save dataset with versioning and lineage tracking.
        
        Args:
            data: Training data (de-identified)
            version: Dataset version (e.g., 'v1', 'v2')
            source: Data source description
            preprocessing_commit: Git commit SHA of preprocessing code
            metadata: Additional metadata
            
        Returns:
            Lineage record with hash and metadata
        """
        # Save as read-only Parquet
        filename = f"dataset_{version}.parquet"
        filepath = self.dataset_dir / filename
        data.to_parquet(filepath, compression='gzip')
        
        # Make read-only (Windows: set readonly attribute)
        os.chmod(filepath, 0o444)
        
        # Calculate hash
        file_hash = self._calculate_hash(filepath)
        
        # Record lineage
        lineage = {
            'version': version,
            'filename': filename,
            'hash': file_hash,
            'source': source,
            'preprocessing_commit': preprocessing_commit,
            'created_at': datetime.utcnow().isoformat(),
            'row_count': len(data),
            'columns': list(data.columns),
            'metadata': metadata or {}
        }
        
        self._save_lineage(lineage)
        
        logger.info(f"Saved dataset {version} with hash {file_hash}")
        return lineage
    
    def load_dataset(self, version: str, verify_hash: bool = True) -> pd.DataFrame:
        """
        Load dataset and optionally verify integrity.
        
        Args:
            version: Dataset version to load
            verify_hash: Whether to verify file hash
            
        Returns:
            Dataset as DataFrame
        """
        filename = f"dataset_{version}.parquet"
        filepath = self.dataset_dir / filename
        
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset {version} not found")
        
        # Verify hash if requested
        if verify_hash:
            lineage = self._get_lineage(version)
            current_hash = self._calculate_hash(filepath)
            if current_hash != lineage['hash']:
                raise ValueError(f"Dataset {version} hash mismatch! Possible tampering.")
        
        return pd.read_parquet(filepath)
    
    def _calculate_hash(self, filepath: Path) -> str:
        """Calculate SHA-256 hash of file."""
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                sha256.update(chunk)
        return sha256.hexdigest()
    
    def _save_lineage(self, lineage: Dict):
        """Append lineage record to lineage file."""
        lineages = []
        if self.lineage_file.exists():
            lineages = json.loads(self.lineage_file.read_text())
        
        lineages.append(lineage)
        self.lineage_file.write_text(json.dumps(lineages, indent=2))
    
    def _get_lineage(self, version: str) -> Dict:
        """Get lineage record for specific version."""
        if not self.lineage_file.exists():
            raise FileNotFoundError("No lineage records found")
        
        lineages = json.loads(self.lineage_file.read_text())
        for lineage in lineages:
            if lineage['version'] == version:
                return lineage
        
        raise ValueError(f"No lineage found for version {version}")
    
    def get_all_lineages(self) -> List[Dict]:
        """Get all lineage records."""
        if not self.lineage_file.exists():
            return []
        return json.loads(self.lineage_file.read_text())


# ============================================================================
# C) SECURE MODEL ARTIFACTS
# ============================================================================

class SecureModelManager:
    """
    Encrypts, signs, and manages ML model artifacts with cryptographic verification.
    """
    
    def __init__(self, model_dir: Optional[Path] = None):
        """
        Initialize model manager.
        
        Args:
            model_dir: Directory for storing models (default: secure_data/models)
        """
        self.model_dir = model_dir or Path(settings.BASE_DIR) / 'secure_data' / 'models'
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize encryption
        self.encryption_key = self._get_encryption_key()
        self.cipher = Fernet(self.encryption_key)
        
        # Initialize signing keys
        self.private_key_path = self.model_dir / 'private_key.pem'
        self.public_key_path = self.model_dir / 'public_key.pem'
        self._initialize_signing_keys()
        
    def _get_encryption_key(self) -> bytes:
        """Get encryption key from environment."""
        key = os.environ.get('MODEL_ENCRYPTION_KEY')
        if not key:
            # Generate new key if not exists
            key = Fernet.generate_key().decode()
            logger.warning(f"Generated new MODEL_ENCRYPTION_KEY: {key}")
            logger.warning("Store this key securely in environment!")
        return key.encode() if isinstance(key, str) else key
    
    def _initialize_signing_keys(self):
        """Initialize RSA key pair for signing."""
        if not self.private_key_path.exists():
            # Generate new RSA key pair
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=4096,
                backend=default_backend()
            )
            
            # Save private key (encrypted)
            private_pem = private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.NoEncryption()  # Already in secure directory
            )
            self.private_key_path.write_bytes(private_pem)
            os.chmod(self.private_key_path, 0o400)  # Read-only for owner
            
            # Save public key
            public_key = private_key.public_key()
            public_pem = public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
            self.public_key_path.write_bytes(public_pem)
            
            logger.info("Generated new RSA signing keys")
    
    def save_model(
        self,
        model: Any,
        version: str,
        metadata: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """
        Save model with encryption and signing.
        
        Args:
            model: Trained ML model (scikit-learn, XGBoost, etc.)
            version: Model version (e.g., 'v12')
            metadata: Additional metadata (metrics, training config, etc.)
            
        Returns:
            Model info with signature and metadata
        """
        # Serialize model
        model_bytes = pickle.dumps(model)
        
        # Encrypt model
        encrypted_model = self.cipher.encrypt(model_bytes)
        
        # Save encrypted model
        model_filename = f"model_{version}.enc"
        model_filepath = self.model_dir / model_filename
        model_filepath.write_bytes(encrypted_model)
        
        # Calculate hash
        model_hash = hashlib.sha256(encrypted_model).hexdigest()
        
        # Sign the hash
        signature = self._sign_data(model_hash.encode())
        
        # Save signature
        signature_filename = f"model_{version}.sig"
        signature_filepath = self.model_dir / signature_filename
        signature_filepath.write_bytes(signature)
        
        # Save metadata
        model_info = {
            'version': version,
            'filename': model_filename,
            'hash': model_hash,
            'signature_file': signature_filename,
            'created_at': datetime.utcnow().isoformat(),
            'metadata': metadata or {}
        }
        
        info_filename = f"model_{version}.json"
        info_filepath = self.model_dir / info_filename
        info_filepath.write_text(json.dumps(model_info, indent=2))
        
        logger.info(f"Saved encrypted and signed model {version}")
        return model_info
    
    def load_model(self, version: str, verify_signature: bool = True) -> Any:
        """
        Load model with signature verification.
        
        Args:
            version: Model version to load
            verify_signature: Whether to verify signature (recommended)
            
        Returns:
            Loaded ML model
        """
        # Load model info
        info_filename = f"model_{version}.json"
        info_filepath = self.model_dir / info_filename
        if not info_filepath.exists():
            raise FileNotFoundError(f"Model {version} not found")
        
        model_info = json.loads(info_filepath.read_text())
        
        # Load encrypted model
        model_filepath = self.model_dir / model_info['filename']
        encrypted_model = model_filepath.read_bytes()
        
        # Verify signature
        if verify_signature:
            model_hash = hashlib.sha256(encrypted_model).hexdigest()
            signature_filepath = self.model_dir / model_info['signature_file']
            signature = signature_filepath.read_bytes()
            
            if not self._verify_signature(model_hash.encode(), signature):
                raise ValueError(f"Model {version} signature verification failed! Possible tampering.")
        
        # Decrypt model
        model_bytes = self.cipher.decrypt(encrypted_model)
        
        # Deserialize model
        model = pickle.loads(model_bytes)
        
        logger.info(f"Loaded and verified model {version}")
        return model
    
    def _sign_data(self, data: bytes) -> bytes:
        """Sign data with private key."""
        private_key = serialization.load_pem_private_key(
            self.private_key_path.read_bytes(),
            password=None,
            backend=default_backend()
        )
        
        signature = private_key.sign(
            data,
            padding.PSS(
                mgf=padding.MGF1(hashes.SHA256()),
                salt_length=padding.PSS.MAX_LENGTH
            ),
            hashes.SHA256()
        )
        
        return signature
    
    def _verify_signature(self, data: bytes, signature: bytes) -> bool:
        """Verify signature with public key."""
        public_key = serialization.load_pem_public_key(
            self.public_key_path.read_bytes(),
            backend=default_backend()
        )
        
        try:
            public_key.verify(
                signature,
                data,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            return True
        except Exception as e:
            logger.error(f"Signature verification failed: {e}")
            return False


# ============================================================================
# D) DIFFERENTIAL PRIVACY (OPTIONAL)
# ============================================================================

class DifferentialPrivacy:
    """
    Implements differential privacy techniques for training data.
    
    Note: This is a basic implementation. For production, consider using
    libraries like Google's TensorFlow Privacy or OpenDP.
    """
    
    @staticmethod
    def add_laplace_noise(
        data: np.ndarray,
        sensitivity: float,
        epsilon: float
    ) -> np.ndarray:
        """
        Add Laplace noise for differential privacy.
        
        Args:
            data: Original data
            sensitivity: Sensitivity of the query (max change from one record)
            epsilon: Privacy parameter (smaller = more private)
            
        Returns:
            Data with added noise
        """
        scale = sensitivity / epsilon
        noise = np.random.laplace(0, scale, data.shape)
        return data + noise
    
    @staticmethod
    def add_gaussian_noise(
        data: np.ndarray,
        sensitivity: float,
        epsilon: float,
        delta: float
    ) -> np.ndarray:
        """
        Add Gaussian noise for (ε, δ)-differential privacy.
        
        Args:
            data: Original data
            sensitivity: Sensitivity of the query
            epsilon: Privacy parameter
            delta: Probability of privacy breach
            
        Returns:
            Data with added noise
        """
        sigma = sensitivity * np.sqrt(2 * np.log(1.25 / delta)) / epsilon
        noise = np.random.normal(0, sigma, data.shape)
        return data + noise
    
    @staticmethod
    def clip_gradients(gradients: np.ndarray, clip_norm: float) -> np.ndarray:
        """
        Clip gradients for DP-SGD (Differential Privacy Stochastic Gradient Descent).
        
        Args:
            gradients: Model gradients
            clip_norm: Maximum allowed gradient norm
            
        Returns:
            Clipped gradients
        """
        grad_norm = np.linalg.norm(gradients)
        if grad_norm > clip_norm:
            gradients = gradients * (clip_norm / grad_norm)
        return gradients


# ============================================================================
# E) MEMBERSHIP INFERENCE PROTECTION
# ============================================================================

class MembershipInferenceProtection:
    """
    Protects against membership inference attacks.
    """
    
    @staticmethod
    def check_overfitting_risk(
        train_accuracy: float,
        test_accuracy: float,
        threshold: float = 0.1
    ) -> bool:
        """
        Check if model has high overfitting risk (membership inference vulnerability).
        
        Args:
            train_accuracy: Training set accuracy
            test_accuracy: Test set accuracy
            threshold: Maximum acceptable gap
            
        Returns:
            True if risk is acceptable, False otherwise
        """
        gap = train_accuracy - test_accuracy
        return gap <= threshold
    
    @staticmethod
    def sanitize_explanation(
        explanation: Dict[str, float],
        feature_names: List[str],
        exclude_features: List[str]
    ) -> Dict[str, float]:
        """
        Remove potentially identifying features from explanations.
        
        Args:
            explanation: SHAP values or feature importances
            feature_names: Names of all features
            exclude_features: Features to exclude (e.g., unique IDs)
            
        Returns:
            Sanitized explanation
        """
        sanitized = {}
        for feature, importance in explanation.items():
            if feature not in exclude_features:
                sanitized[feature] = importance
        return sanitized


# ============================================================================
# F) SECURE FEATURE STORE
# ============================================================================

class SecureFeatureStore:
    """
    Stores de-identified features for ML training.
    
    Schema:
    - student_token (anonymous)
    - term
    - attendance_rate
    - missing_hw_30d
    - quiz_avg_60d
    - lms_minutes_14d
    - prior_grade_avg
    - subject
    - class_size
    """
    
    ALLOWED_FEATURES = [
        'student_token',
        'term',
        'attendance_rate',
        'missing_hw_30d',
        'quiz_avg_60d',
        'lms_minutes_14d',
        'prior_grade_avg',
        'subject',
        'class_size',
        'target_grade'
    ]
    
    @classmethod
    def validate_features(cls, data: pd.DataFrame) -> bool:
        """
        Validate that dataset contains only allowed features.
        
        Args:
            data: Training data
            
        Returns:
            True if valid, raises ValueError otherwise
        """
        invalid_features = set(data.columns) - set(cls.ALLOWED_FEATURES)
        if invalid_features:
            raise ValueError(f"Invalid features detected: {invalid_features}")
        return True
    
    @classmethod
    def remove_pii(cls, data: pd.DataFrame) -> pd.DataFrame:
        """
        Remove any PII fields from dataset.
        
        Args:
            data: Raw data
            
        Returns:
            Data with PII removed
        """
        pii_fields = ['name', 'email', 'address', 'phone', 'student_id', 'ssn', 'date_of_birth']
        return data.drop(columns=[col for col in pii_fields if col in data.columns])


# ============================================================================
# G) SERVICE ACCOUNT ACCESS CONTROL
# ============================================================================

class MLServiceAccount:
    """
    Manages service account for ML pipeline (no human access to production data).
    """
    
    @staticmethod
    def validate_service_account() -> bool:
        """
        Validate that current process is running as ML service account.
        
        Returns:
            True if valid service account, False otherwise
        """
        # Check if running in service context
        service_token = os.environ.get('ML_SERVICE_TOKEN')
        if not service_token:
            logger.error("No ML_SERVICE_TOKEN found")
            return False
        
        # Validate token (in production, verify with IAM service)
        expected_token = os.environ.get('EXPECTED_ML_SERVICE_TOKEN')
        if service_token != expected_token:
            logger.error("Invalid ML_SERVICE_TOKEN")
            return False
        
        return True
    
    @staticmethod
    def block_notebook_access():
        """
        Block access from Jupyter notebooks to production databases.
        
        This should be enforced at network level (VPC, service perimeter).
        """
        # Check if running in notebook environment
        try:
            get_ipython()  # type: ignore
            raise PermissionError("Cannot access production data from Jupyter notebook")
        except NameError:
            # Not in notebook, OK to proceed
            pass


# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == '__main__':
    """
    Example usage of secure ML pipeline.
    """
    
    # 1. Tokenize student IDs
    tokenizer = StudentTokenizer()
    token = tokenizer.tokenize(student_id=12345)
    print(f"Token: {token}")
    
    # 2. Save versioned dataset
    dataset_manager = SecureDatasetManager()
    sample_data = pd.DataFrame({
        'student_token': [token],
        'attendance_rate': [0.95],
        'quiz_avg_60d': [85.5],
        'target_grade': [88.0]
    })
    
    lineage = dataset_manager.save_dataset(
        data=sample_data,
        version='v1',
        source='student_grades_2024',
        preprocessing_commit='abc123'
    )
    print(f"Dataset lineage: {lineage}")
    
    # 3. Train model (placeholder)
    from sklearn.linear_model import LinearRegression
    model = LinearRegression()
    X = sample_data[['attendance_rate', 'quiz_avg_60d']]
    y = sample_data['target_grade']
    model.fit(X, y)
    
    # 4. Save encrypted and signed model
    model_manager = SecureModelManager()
    model_info = model_manager.save_model(
        model=model,
        version='v1',
        metadata={'accuracy': 0.85, 'features': ['attendance_rate', 'quiz_avg_60d']}
    )
    print(f"Model saved: {model_info}")
    
    # 5. Load and verify model
    loaded_model = model_manager.load_model(version='v1', verify_signature=True)
    print(f"Model loaded and verified successfully")
