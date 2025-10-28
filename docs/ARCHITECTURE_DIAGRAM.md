# External Integration System Architecture

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SCHOOL SYSTEMS                           │
│  ┌──────────────┐  ┌──────────┐  ┌─────────┐  ┌─────────────┐     │
│  │   Google     │  │  Canvas  │  │ Moodle  │  │ PowerSchool │ ... │
│  │  Classroom   │  │   LMS    │  │         │  │             │     │
│  └──────┬───────┘  └────┬─────┘  └────┬────┘  └──────┬──────┘     │
└─────────┼────────────────┼─────────────┼──────────────┼─────────────┘
          │                │             │              │
          │                │             │              │
          ▼                ▼             ▼              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         API ADAPTERS                                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  BaseAPIAdapter (Abstract)                                    │  │
│  │  - Authentication                                             │  │
│  │  - Rate Limiting                                              │  │
│  │  - Error Handling                                             │  │
│  │  - Retry Logic                                                │  │
│  └──────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌─────────────┐  ┌────────────┐  ┌───────────┐  ┌──────────────┐ │
│  │  Google     │  │  Canvas    │  │  Moodle   │  │ PowerSchool  │ │
│  │  Adapter    │  │  Adapter   │  │  Adapter  │  │  Adapter     │ │
│  └─────────────┘  └────────────┘  └───────────┘  └──────────────┘ │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      CELERY TASK QUEUE                               │
│  ┌────────────────────────────────────────────────────────────┐    │
│  │  Background Tasks                                           │    │
│  │  • sync_external_data()                                     │    │
│  │  • generate_prediction_from_external_data()                 │    │
│  │  • create_alert_notification()                              │    │
│  │  • scheduled_sync_all_connections()                         │    │
│  │  • cleanup_old_fetched_data()                               │    │
│  └────────────────────────────────────────────────────────────┘    │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      DATABASE (PostgreSQL)                           │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │  External Integration Models                               │     │
│  │  • ExternalSystemConnection (encrypted API keys)           │     │
│  │  • SyncLog (audit trail)                                   │     │
│  │  • StudentDataMapping (ID mapping)                         │     │
│  │  • FetchedData (raw data, 90-day retention)                │     │
│  │  • PredictionAccessLog (privacy compliance)                │     │
│  └───────────────────────────────────────────────────────────┘     │
│                                                                      │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │  Core Models                                               │     │
│  │  • StudentProfile                                          │     │
│  │  • PredictionHistory                                       │     │
│  │  • AlertNotification                                       │     │
│  └───────────────────────────────────────────────────────────┘     │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      ML PREDICTION ENGINE                            │
│  ┌───────────────────────────────────────────────────────────┐     │
│  │  Hybrid Ensemble Model (93.1% accuracy)                    │     │
│  │  • LSTM (40%) - Sequential patterns                        │     │
│  │  • XGBoost (35%) - Non-linear relationships                │     │
│  │  • Random Forest (25%) - Feature interactions              │     │
│  └───────────────────────────────────────────────────────────┘     │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      REST API (Django REST Framework)                │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  ADMIN ENDPOINTS (Admin Only)                             │      │
│  │  • /api/external-connections/                             │      │
│  │  • /api/external-connections/{id}/test_connection/        │      │
│  │  • /api/external-connections/{id}/sync_now/               │      │
│  │  • /api/privacy/access_logs/                              │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  TEACHER ENDPOINTS (Teachers + Admins)                    │      │
│  │  • /api/teacher-predictions/                              │      │
│  │  • /api/teacher-predictions/at_risk_students/             │      │
│  │  • /api/teacher-predictions/class_overview/               │      │
│  │  • /api/data-sync/sync_status/                            │      │
│  └──────────────────────────────────────────────────────────┘      │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────┐      │
│  │  STUDENT ENDPOINTS (Students Only - Own Data)             │      │
│  │  • /api/student-predictions/                              │      │
│  │  • /api/student-predictions/latest/                       │      │
│  │  • /api/student-predictions/trends/                       │      │
│  └──────────────────────────────────────────────────────────┘      │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      FRONTEND (Your App)                             │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌──────────────┐ │
│  │  Student   │  │  Teacher   │  │   Admin    │  │   Mobile     │ │
│  │  Dashboard │  │  Dashboard │  │  Dashboard │  │     App      │ │
│  └────────────┘  └────────────┘  └────────────┘  └──────────────┘ │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Data Flow: Student Views Prediction

```
┌─────────────┐
│   Student   │
│  (Alice)    │
└──────┬──────┘
       │ 1. GET /api/student-predictions/latest/
       │    Authorization: Token abc123
       ▼
┌──────────────────────────────┐
│  StudentPredictionViewSet    │
│  • Check IsStudent permission │
│  • Filter to Alice's data     │
│  • Log access (compliance)    │
└──────┬───────────────────────┘
       │ 2. Query database
       ▼
┌──────────────────────────────┐
│  Database                    │
│  • Get predictions WHERE     │
│    student.user = Alice      │
│  • Create PredictionAccessLog│
└──────┬───────────────────────┘
       │ 3. Return prediction
       ▼
┌──────────────────────────────┐
│  Response                    │
│  {                           │
│    "predicted_grade": 85.5,  │
│    "confidence": 0.92,       │
│    "risk_level": "low"       │
│  }                           │
└──────────────────────────────┘
```

---

## Data Flow: Teacher Views All Students

```
┌─────────────┐
│   Teacher   │
│  (Mr. Bob)  │
└──────┬──────┘
       │ 1. GET /api/teacher-predictions/at_risk_students/
       │    Authorization: Token xyz789
       ▼
┌──────────────────────────────┐
│  TeacherPredictionViewSet    │
│  • Check IsTeacher permission │
│  • NO student filtering       │
│  • Log access (compliance)    │
└──────┬───────────────────────┘
       │ 2. Query database
       ▼
┌──────────────────────────────┐
│  Database                    │
│  • Get ALL predictions       │
│  • Filter risk_level = high  │
│  • Create PredictionAccessLog│
└──────┬───────────────────────┘
       │ 3. Return all at-risk students
       ▼
┌──────────────────────────────┐
│  Response                    │
│  {                           │
│    "at_risk_students": [     │
│      {"name": "Alice", ...}, │
│      {"name": "Charlie", ...}│
│    ]                         │
│  }                           │
└──────────────────────────────┘
```

---

## Data Flow: Automatic Sync (Hourly)

```
┌─────────────┐
│ Celery Beat │ (Scheduler)
│  Hourly     │
└──────┬──────┘
       │ 1. Trigger scheduled_sync_all_connections()
       ▼
┌──────────────────────────────┐
│  Celery Worker               │
│  • Get all active connections│
│  • Check if sync is due      │
└──────┬───────────────────────┘
       │ 2. For each connection
       ▼
┌──────────────────────────────┐
│  sync_external_data()        │
│  • Create SyncLog            │
│  • Set status = in_progress  │
└──────┬───────────────────────┘
       │ 3. Fetch from external API
       ▼
┌──────────────────────────────┐
│  API Adapter                 │
│  • adapter.fetch_student_data│
│  • Check rate limit          │
│  • Handle errors             │
└──────┬───────────────────────┘
       │ 4. Store raw data
       ▼
┌──────────────────────────────┐
│  FetchedData Model           │
│  • Save raw JSON             │
│  • Set 90-day expiration     │
└──────┬───────────────────────┘
       │ 5. Transform & predict
       ▼
┌──────────────────────────────┐
│  generate_prediction()       │
│  • Transform to ML features  │
│  • Run ensemble prediction   │
│  • Save to PredictionHistory │
└──────┬───────────────────────┘
       │ 6. Check risk level
       ▼
┌──────────────────────────────┐
│  create_alert_notification() │
│  • If high/critical risk     │
│  • Notify teachers/admins    │
│  • Email/SMS alert           │
└──────┬───────────────────────┘
       │ 7. Update sync log
       ▼
┌──────────────────────────────┐
│  SyncLog                     │
│  • Set status = completed    │
│  • Log records processed     │
│  • Update connection status  │
└──────────────────────────────┘
```

---

## Privacy Enforcement Architecture

```
┌───────────────────────────────────────────────────────────┐
│                    PRIVACY LAYERS                          │
├───────────────────────────────────────────────────────────┤
│                                                            │
│  Layer 1: Permission Classes                              │
│  ┌──────────────────────────────────────────────────┐    │
│  │  • IsStudent - Students only                      │    │
│  │  • IsTeacherOrAdmin - Teachers + Admins          │    │
│  │  • IsAdminUser - Admins only                     │    │
│  │  • CanViewStudentData - Object-level permissions │    │
│  └──────────────────────────────────────────────────┘    │
│                                                            │
│  Layer 2: Queryset Filtering                              │
│  ┌──────────────────────────────────────────────────┐    │
│  │  def get_queryset(self):                          │    │
│  │      if student:                                  │    │
│  │          return predictions.filter(student=user)  │    │
│  │      if teacher:                                  │    │
│  │          return predictions.all()                 │    │
│  └──────────────────────────────────────────────────┘    │
│                                                            │
│  Layer 3: Object-Level Permissions                        │
│  ┌──────────────────────────────────────────────────┐    │
│  │  def has_object_permission(self, obj):            │    │
│  │      if teacher or admin:                         │    │
│  │          return True                              │    │
│  │      return obj.student.user == request.user      │    │
│  └──────────────────────────────────────────────────┘    │
│                                                            │
│  Layer 4: Audit Logging                                   │
│  ┌──────────────────────────────────────────────────┐    │
│  │  PredictionAccessLog.objects.create(              │    │
│  │      student=student,                             │    │
│  │      accessed_by=request.user,                    │    │
│  │      access_type='view',                          │    │
│  │      ip_address='192.168.1.10'                    │    │
│  │  )                                                │    │
│  └──────────────────────────────────────────────────┘    │
│                                                            │
│  Layer 5: Data Encryption                                 │
│  ┌──────────────────────────────────────────────────┐    │
│  │  • API keys encrypted with Fernet (AES-128)       │    │
│  │  • Encryption key in environment variable         │    │
│  │  • Never log decrypted keys                       │    │
│  └──────────────────────────────────────────────────┘    │
│                                                            │
└───────────────────────────────────────────────────────────┘
```

---

## Security Features

### 1. API Key Encryption
```python
from cryptography.fernet import Fernet

# Encrypt
cipher = Fernet(settings.ENCRYPTION_KEY)
encrypted = cipher.encrypt(api_key.encode())

# Decrypt (only when needed)
decrypted = cipher.decrypt(encrypted).decode()
```

### 2. Rate Limiting
```python
def check_rate_limit(self):
    if self.request_count_current_hour >= self.rate_limit_per_hour:
        return False
    return True
```

### 3. Audit Logging
```python
# Every access is logged
PredictionAccessLog.objects.create(
    student=student,
    accessed_by=user,
    access_type='view',
    ip_address=get_client_ip(request)
)
```

### 4. Data Retention
```python
# Auto-delete after 90 days
cutoff = timezone.now() - timedelta(days=90)
FetchedData.objects.filter(fetched_at__lt=cutoff).delete()
```

---

## Performance Features

### 1. Database Indexing
```python
class Meta:
    indexes = [
        models.Index(fields=['student', 'prediction_date']),
        models.Index(fields=['connection', 'status']),
        models.Index(fields=['student', 'accessed_at']),
    ]
```

### 2. Async Processing
- Celery for background tasks
- Non-blocking API calls
- Automatic retries on failures

### 3. Caching
- Redis caching for predictions
- 1-hour cache TTL
- Cache invalidation on new predictions

---

## Technology Stack

| Component | Technology | Purpose |
|-----------|-----------|---------|
| Web Framework | Django 5.2.7 | Backend API |
| API Framework | Django REST Framework | REST endpoints |
| Database | PostgreSQL | Data storage |
| Task Queue | Celery | Background jobs |
| Message Broker | Redis | Celery backend |
| ML Framework | scikit-learn, XGBoost | Predictions |
| Encryption | cryptography (Fernet) | API key security |
| HTTP Client | requests | External APIs |

---

## Deployment Checklist

- [ ] Generate encryption key
- [ ] Set environment variables
- [ ] Run database migrations
- [ ] Start Redis server
- [ ] Start Celery worker
- [ ] Start Celery beat
- [ ] Configure HTTPS
- [ ] Set up monitoring
- [ ] Test all permissions
- [ ] Verify audit logging
- [ ] Test data cleanup

---

**Ready to deploy!** 🚀
