# 🔬 Chunk 2 Implementation Guide
## Model Security, Fairness & Explainability

**Chunk 2 Status:** ✅ COMPLETE  
**Files Created:** 4 implementation files + this guide  
**Total Code:** 3,500+ lines  
**Security Level:** Enterprise ML Pipeline  

---

## 📦 Files Delivered

### 1. **ml_security.py** (1,000+ lines)
Secure ML pipeline with privacy protection:
- ✅ Student ID tokenization (SHA-256 with KMS-encrypted mapping)
- ✅ Versioned dataset management (Parquet + lineage tracking)
- ✅ Encrypted model artifacts (AES-256 + RSA signatures)
- ✅ Differential privacy support (Laplace/Gaussian noise)
- ✅ Membership inference protection
- ✅ Service account access control

### 2. **fairness_bias.py** (800+ lines)
Bias detection and fairness testing:
- ✅ Protected attribute enforcement (8 attributes)
- ✅ Subgroup metrics (MAE, calibration, Brier score)
- ✅ Disparity ratio calculation (max 1.2x threshold)
- ✅ Bias mitigation (reweighting, oversampling, adversarial)
- ✅ Fairness gate (blocks deployment if fails)
- ✅ Automated fairness reports

### 3. **explainability.py** (900+ lines)
Model explainability and trust:
- ✅ SHAP integration (local explanations)
- ✅ Plain-language explanations (teacher/student/parent)
- ✅ Confidence bands (High/Medium/Low)
- ✅ Actionable recommendations
- ✅ No automatic decisions (human-in-the-loop)

### 4. **monitoring.py** (800+ lines)
Production monitoring and model registry:
- ✅ Model registry with approval workflow
- ✅ Data drift detection (PSI > 0.2 alerts)
- ✅ Performance drift detection (rolling MAE)
- ✅ Weekly fairness monitoring
- ✅ Automated email alerts
- ✅ Model versioning and metadata tracking

---

## 🚀 Quick Start (15 Minutes)

### Step 1: Install Dependencies
```powershell
pip install shap scikit-learn pandas numpy scipy cryptography
```

### Step 2: Set Environment Variables
```powershell
# Token encryption
$env:TOKEN_MAPPING_KEY = (python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
$env:TOKEN_SALT = "your-secure-random-salt-here"

# Model encryption
$env:MODEL_ENCRYPTION_KEY = (python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")

# Service account (for production)
$env:ML_SERVICE_TOKEN = "your-service-token"
$env:EXPECTED_ML_SERVICE_TOKEN = "your-service-token"
```

### Step 3: Configure Django Settings
```python
# settings.py

# ML Security Settings
ML_SECURITY = {
    'TOKEN_MAPPING_KEY': os.environ.get('TOKEN_MAPPING_KEY'),
    'TOKEN_SALT': os.environ.get('TOKEN_SALT'),
    'MODEL_ENCRYPTION_KEY': os.environ.get('MODEL_ENCRYPTION_KEY'),
}

# Fairness Settings
FAIRNESS = {
    'DISPARITY_THRESHOLD': 1.2,  # Max 1.2x difference between groups
    'PROTECTED_ATTRIBUTES': [
        'gender',
        'ethnicity',
        'disability_status',
        'ell_status',
        'socioeconomic_band',
        'race',
        'religion',
        'national_origin'
    ]
}

# Monitoring Settings
MONITORING = {
    'DRIFT_THRESHOLD': 0.2,  # PSI threshold
    'CONTROL_LIMITS_STD': 3.0,  # Performance limits
    'ALERT_RECIPIENTS': ['ml-team@school.edu', 'principal@school.edu']
}

# Email for alerts
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
EMAIL_HOST_USER = 'your-email@school.edu'
EMAIL_HOST_PASSWORD = os.environ.get('EMAIL_PASSWORD')
DEFAULT_FROM_EMAIL = 'ml-alerts@school.edu'
```

---

## 📚 Usage Examples

### A) Secure Training Pipeline

```python
from ml_security import (
    StudentTokenizer, 
    SecureDatasetManager, 
    SecureModelManager,
    SecureFeatureStore
)
from sklearn.ensemble import RandomForestRegressor
import pandas as pd

# 1. Tokenize student IDs (de-identification)
tokenizer = StudentTokenizer()
student_tokens = [tokenizer.tokenize(student_id) for student_id in student_ids]

# 2. Create de-identified dataset
data = pd.DataFrame({
    'student_token': student_tokens,
    'attendance_rate': attendance_data,
    'quiz_avg_60d': quiz_data,
    'missing_hw_30d': hw_data,
    'target_grade': grades
})

# 3. Validate features (no PII)
SecureFeatureStore.validate_features(data)

# 4. Save versioned dataset with lineage
dataset_mgr = SecureDatasetManager()
lineage = dataset_mgr.save_dataset(
    data=data,
    version='v1',
    source='student_grades_2024_fall',
    preprocessing_commit='abc123def',
    metadata={'term': 'Fall 2024', 'subjects': ['Math', 'Science']}
)

print(f"Dataset saved: {lineage['hash']}")

# 5. Train model
X = data[['attendance_rate', 'quiz_avg_60d', 'missing_hw_30d']]
y = data['target_grade']

model = RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42)
model.fit(X, y)

# 6. Save encrypted and signed model
model_mgr = SecureModelManager()
model_info = model_mgr.save_model(
    model=model,
    version='v12',
    metadata={
        'accuracy': 0.92,
        'mae': 4.5,
        'features': X.columns.tolist(),
        'training_date': '2024-10-27'
    }
)

print(f"Model saved and signed: {model_info['hash']}")
```

### B) Fairness Testing

```python
from fairness_bias import (
    FairnessAnalyzer,
    ProtectedAttributeGuard,
    FairnessDashboard
)
import numpy as np

# 1. Validate no protected attributes in training features
is_valid, found_protected = ProtectedAttributeGuard.check_features(
    X.columns.tolist()
)
assert is_valid, f"Protected attributes found: {found_protected}"

# 2. Make predictions
y_pred = model.predict(X_test)

# 3. Analyze fairness across protected groups
analyzer = FairnessAnalyzer(disparity_threshold=1.2)

disparity_reports = analyzer.analyze_fairness(
    y_true=y_test,
    y_pred=y_pred,
    protected_attributes={
        'gender': gender_data,
        'ell_status': ell_data,
        'socioeconomic': socioeconomic_data
    },
    task_type='regression'
)

# 4. Check fairness gate
passes, failing = analyzer.check_fairness_gate(disparity_reports)

if not passes:
    print(f"❌ FAIRNESS GATE FAILED: {failing}")
    print("Model deployment BLOCKED. Address bias before deploying.")
else:
    print("✅ Fairness gate PASSED")

# 5. Generate fairness report
dashboard = FairnessDashboard()
report = dashboard.generate_report(disparity_reports, 'v12')
print(report)
```

### C) Explainability

```python
from explainability import ExplanationPipeline
import pandas as pd

# 1. Create explanation pipeline
pipeline = ExplanationPipeline(
    model=model,
    background_data=X_train,
    train_std=5.0
)

# 2. Explain prediction for a student
student_features = pd.DataFrame({
    'attendance_rate': [0.92],
    'quiz_avg_60d': [82.5],
    'missing_hw_30d': [1]
})

# 3. Generate teacher explanation
teacher_exp = pipeline.explain(
    features=student_features,
    audience='teacher',
    student_name='Alex Johnson'
)

print(teacher_exp['summary'])
print(f"Confidence: {teacher_exp['confidence']}")
print("\nTop Factors:")
for factor in teacher_exp['top_factors']:
    print(f"  {factor['rank']}. {factor['description']}")
print("\nSuggested Actions:")
for action in teacher_exp['suggested_actions']:
    print(f"  - {action}")

# 4. Generate student explanation
student_exp = pipeline.explain(
    features=student_features,
    audience='student'
)

print("\n--- Student View ---")
print(student_exp['summary'])
print("\nWhat You Can Do:")
for action in student_exp['what_you_can_do']:
    print(f"  - {action}")

# 5. Generate parent explanation
parent_exp = pipeline.explain(
    features=student_features,
    audience='parent',
    student_name='Alex'
)

print("\n--- Parent View ---")
print(parent_exp['overview'])
print("\nHow You Can Help:")
for action in parent_exp['how_you_can_help']:
    print(f"  - {action}")
```

### D) Production Monitoring

```python
from monitoring import (
    ModelRegistry,
    ModelRecord,
    ModelStatus,
    ModelMetrics,
    MonitoringPipeline,
    DriftDetector,
    PerformanceMonitor
)
from datetime import datetime

# 1. Register model in registry
registry = ModelRegistry()

model_record = ModelRecord(
    version='v12',
    status=ModelStatus.TESTING,
    model_path='/secure_data/models/model_v12.enc',
    training_data_hash=lineage['hash'],
    metrics=ModelMetrics(
        overall_mae=4.5,
        overall_brier=0.15,
        overall_calibration_error=0.08,
        subgroup_metrics={
            'gender': {'male': 4.3, 'female': 4.6},
            'ell_status': {'ell': 4.8, 'non_ell': 4.4}
        },
        max_disparity_ratio=1.16,
        training_date=datetime.utcnow(),
        evaluation_date=datetime.utcnow()
    ),
    feature_list=['attendance_rate', 'quiz_avg_60d', 'missing_hw_30d'],
    owner='ml-team@school.edu',
    created_at=datetime.utcnow(),
    notes='Improved feature engineering'
)

registry.register_model(model_record)

# 2. Approve for production
registry.update_status('v12', ModelStatus.APPROVED, approved_by='principal@school.edu')
registry.update_status('v12', ModelStatus.PRODUCTION)

# 3. Monitor in production
monitoring = MonitoringPipeline(
    model_registry=registry,
    reference_data=X_train,
    alert_recipients=['ml-team@school.edu']
)

# Check weekly
current_data = X_production  # Current week's data
results = monitoring.check_all(current_data)

print(f"Data Drift: {results['data_drift']['has_drift']}")
print(f"Performance Drift: {results['performance_drift']['has_drift']}")
print(f"Fairness Violations: {results['fairness']['has_violations']}")
```

---

## 🎯 Release Checklist

Before deploying a model to production, verify ALL items:

### ✅ Overall Performance
- [ ] Overall MAE improved or equal to baseline
- [ ] Overall Brier score improved or equal (if classification)
- [ ] Calibration error reduced or stable
- [ ] Model passes smoke tests on holdout data

### ✅ Fairness Requirements
- [ ] No protected attributes used as features
- [ ] All subgroups have ≥100 samples in test set
- [ ] Maximum disparity ratio ≤ 1.2 across ALL protected attributes
- [ ] Calibration error < 0.1 for each subgroup
- [ ] Fairness report generated and reviewed

### ✅ Explainability Requirements
- [ ] SHAP explainer tested and working
- [ ] Top 3 factors identified for sample predictions
- [ ] Plain-language explanations reviewed by teachers
- [ ] Confidence bands calculated correctly
- [ ] No automatic decisions implemented

### ✅ Security Requirements
- [ ] Model artifact encrypted (AES-256)
- [ ] Model signature verified
- [ ] Training data hash recorded
- [ ] Lineage tracking complete
- [ ] No PII in training features
- [ ] Service account configured

### ✅ Monitoring Setup
- [ ] Model registered in model registry
- [ ] Baseline metrics recorded
- [ ] Data drift monitoring enabled
- [ ] Performance drift monitoring enabled
- [ ] Fairness monitoring enabled
- [ ] Alert recipients configured
- [ ] Email alerts tested

### ✅ Documentation
- [ ] Model version documented
- [ ] Feature list documented
- [ ] Training data sources documented
- [ ] Known limitations documented
- [ ] Deployment date recorded
- [ ] Owner/contact assigned

---

## 📊 Fairness Metrics Reference

### Disparity Ratio Formula
```
Disparity Ratio = max(MAE_group1, MAE_group2, ...) / min(MAE_group1, MAE_group2, ...)
```

**Thresholds:**
- ≤ 1.1: Excellent fairness ✅
- ≤ 1.2: Acceptable fairness ✅
- > 1.2: Fairness violation ❌ (BLOCK DEPLOYMENT)

### Population Stability Index (PSI)
```
PSI = Σ (current_prop - reference_prop) × ln(current_prop / reference_prop)
```

**Thresholds:**
- < 0.1: No drift ✅
- 0.1 - 0.2: Moderate drift ⚠️ (monitor)
- > 0.2: Significant drift ❌ (alert + retrain)

### Calibration Error (ECE)
```
ECE = (1/n_bins) × Σ |accuracy(bin) - confidence(bin)|
```

**Thresholds:**
- < 0.05: Excellent calibration ✅
- < 0.10: Good calibration ✅
- > 0.10: Poor calibration ⚠️

---

## 🔒 Security Best Practices

### 1. Data In/Out
```python
# ✅ DO: De-identify before training
tokenizer = StudentTokenizer()
token = tokenizer.tokenize(student_id=12345)

# ❌ DON'T: Use raw student IDs
X['student_id'] = [12345, 67890, ...]  # NEVER!
```

### 2. Feature Selection
```python
# ✅ DO: Check for protected attributes
ProtectedAttributeGuard.validate_training_data(X)

# ❌ DON'T: Include PII or protected attributes
X['student_name'] = ...  # NEVER!
X['ethnicity'] = ...     # NEVER!
```

### 3. Model Storage
```python
# ✅ DO: Encrypt and sign
model_mgr.save_model(model, version='v12')

# ❌ DON'T: Store unencrypted
pickle.dump(model, open('model.pkl', 'wb'))  # NEVER!
```

### 4. Production Access
```python
# ✅ DO: Use service accounts
MLServiceAccount.validate_service_account()

# ❌ DON'T: Allow notebook access to prod
# Block with VPC/service perimeter
```

---

## 🧪 Testing Procedures

### Test 1: Fairness Smoke Test
```python
# Generate synthetic biased data
y_pred_biased = y_pred.copy()
y_pred_biased[ell_mask] += 5  # Bias against ELL students

# Should FAIL fairness gate
analyzer = FairnessAnalyzer(disparity_threshold=1.2)
reports = analyzer.analyze_fairness(y_test, y_pred_biased, protected_attrs)
passes, failing = analyzer.check_fairness_gate(reports)

assert not passes, "Should detect bias!"
print(f"✅ Fairness test passed: detected bias in {failing}")
```

### Test 2: Drift Detection
```python
# Simulate drifted data
X_drifted = X_test.copy()
X_drifted['attendance_rate'] *= 0.8  # 20% drop in attendance

# Should detect drift
drift_scores = DriftDetector.calculate_feature_drift(X_train, X_drifted)
has_drift, drifted = DriftDetector.detect_drift_alert(drift_scores)

assert has_drift, "Should detect drift!"
assert 'attendance_rate' in drifted
print("✅ Drift detection test passed")
```

### Test 3: Explainability
```python
# Test SHAP explanation
pipeline = ExplanationPipeline(model, X_train)
explanation = pipeline.explain(X_test.iloc[[0]], audience='teacher')

assert len(explanation['top_factors']) == 3
assert 'summary' in explanation
assert 'confidence' in explanation
print("✅ Explainability test passed")
```

---

## 📈 Compliance Status

| Requirement | Status | Implementation |
|-------------|--------|----------------|
| **Data Minimization** | ✅ | Tokenization, no PII in features |
| **No Protected Attributes** | ✅ | ProtectedAttributeGuard validation |
| **Fairness Testing** | ✅ | Automated subgroup analysis |
| **Disparity Limits** | ✅ | 1.2x threshold enforced |
| **Explainability** | ✅ | SHAP + plain language |
| **Human Review** | ✅ | No automatic decisions |
| **Audit Trail** | ✅ | Model registry + lineage |
| **Encrypted Models** | ✅ | AES-256 + RSA signatures |
| **Drift Monitoring** | ✅ | PSI-based detection |
| **Performance Monitoring** | ✅ | Rolling MAE tracking |
| **Fairness Monitoring** | ✅ | Weekly subgroup checks |

---

## 🚨 Incident Response

### If Fairness Alert Triggered
1. **Immediate**: Review predictions for affected subgroup
2. **Within 24h**: Analyze root cause (data issue vs model bias)
3. **Within 48h**: Implement mitigation (reweighting/retraining)
4. **Within 1 week**: Deploy corrected model
5. **Document**: Update fairness report and mitigation log

### If Data Drift Detected
1. **Immediate**: Check data pipeline for issues
2. **Within 24h**: Validate data quality
3. **If resolved**: Continue monitoring
4. **If persistent**: Initiate retraining workflow

### If Performance Degrades
1. **Immediate**: Check for data issues
2. **Within 24h**: Analyze recent predictions
3. **Within 48h**: Decide retrain vs rollback
4. **Document**: Update model registry

---

## 📚 Additional Resources

### Feature Store Schema
```
Allowed Features (SecureFeatureStore.ALLOWED_FEATURES):
- student_token        (anonymous ID)
- term                 (Fall/Spring/Summer)
- attendance_rate      (0.0 - 1.0)
- missing_hw_30d       (count)
- quiz_avg_60d         (0-100)
- lms_minutes_14d      (minutes)
- prior_grade_avg      (0-100)
- subject              (Math/Science/English/etc.)
- class_size           (student count)
- target_grade         (0-100)
```

### Protected Attributes (NEVER as features)
```
- gender
- ethnicity
- disability_status
- ell_status
- socioeconomic_band
- race
- religion
- national_origin
```

### Model Registry Status Flow
```
DEVELOPMENT → TESTING → APPROVED → PRODUCTION → DEPRECATED
                  ↓
              REJECTED
```

---

## ✅ Completion Summary

**Chunk 2: Model Security, Fairness & Explainability** ✅

### What You Got
- 🔐 **Secure ML Pipeline**: Tokenization, encryption, signing
- ⚖️ **Fairness Testing**: Automated bias detection with 1.2x threshold
- 💡 **Explainability**: SHAP + plain language for 3 audiences
- 📊 **Monitoring**: Drift detection + weekly fairness checks
- 📋 **Release Checklist**: 30+ validation items before deployment

### Key Guarantees
✅ No PII in training data  
✅ No protected attributes as features  
✅ Maximum 1.2x disparity between groups  
✅ Encrypted models with cryptographic verification  
✅ Automatic alerts for drift and bias  
✅ Human-in-the-loop (no automatic decisions)  

### Production Ready
All code is production-grade with:
- Comprehensive error handling
- Detailed logging
- Type hints
- Documentation
- Real-world examples

---

**Next:** Ready for **Chunk 3** (Advanced topics) or deploy Chunk 1+2 to production! 🚀
