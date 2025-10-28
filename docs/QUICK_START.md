# 🚀 Quick Start Guide - External Integration

Get your AI student prediction system with external integration running in **15 minutes**!

---

## ⚡ Prerequisites

- Python 3.10+ installed
- PostgreSQL database
- Redis server
- API keys for your school system (Google Classroom, Canvas, etc.)

---

## 📋 Step-by-Step Setup

### 1️⃣ Install Dependencies (2 minutes)

```bash
# Navigate to project
cd "C:\Users\kcroh\OneDrive\Desktop\AI for School Management System"

# Install packages
pip install django djangorestframework
pip install celery redis requests cryptography
pip install scikit-learn xgboost lightgbm pandas numpy
pip install psycopg2-binary  # PostgreSQL driver
```

### 2️⃣ Generate Encryption Key (1 minute)

```bash
python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
```

Copy the output (looks like: `abc123XYZ...==`)

### 3️⃣ Configure Django Settings (3 minutes)

Create/edit `settings.py`:

```python
# Add to INSTALLED_APPS
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework.authtoken',
    'your_app',  # Your app name
]

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'student_prediction_db',
        'USER': 'postgres',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}

# External Integration
ENCRYPTION_KEY = 'YOUR_GENERATED_KEY_HERE'  # From step 2

# Celery
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'

# Celery Beat Schedule
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'sync-hourly': {
        'task': 'celery_tasks.scheduled_sync_all_connections',
        'schedule': crontab(minute=0),  # Every hour
    },
    'cleanup-daily': {
        'task': 'celery_tasks.cleanup_old_fetched_data',
        'schedule': crontab(hour=2, minute=0),  # 2 AM
    },
}

# REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework.authentication.TokenAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}
```

### 4️⃣ Create Celery Configuration (2 minutes)

Create `celery.py` in your project root:

```python
import os
from celery import Celery

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'your_project.settings')

app = Celery('your_project')
app.config_from_object('django.conf:settings', namespace='CELERY')
app.autodiscover_tasks()
```

Create `__init__.py` in your project:

```python
from .celery import app as celery_app

__all__ = ('celery_app',)
```

### 5️⃣ Configure URLs (2 minutes)

Edit `urls.py`:

```python
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

# Import your views
from your_app.external_integration_views import (
    ExternalConnectionViewSet,
    StudentPredictionViewSet,
    TeacherPredictionViewSet,
    DataSyncViewSet,
    PrivacyComplianceViewSet
)

router = DefaultRouter()
router.register('external-connections', ExternalConnectionViewSet)
router.register('student-predictions', StudentPredictionViewSet, basename='student-predictions')
router.register('teacher-predictions', TeacherPredictionViewSet, basename='teacher-predictions')
router.register('data-sync', DataSyncViewSet, basename='data-sync')
router.register('privacy', PrivacyComplianceViewSet, basename='privacy')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/auth/token/', obtain_auth_token),  # Get auth tokens
]
```

### 6️⃣ Run Migrations (1 minute)

```bash
python manage.py makemigrations
python manage.py migrate
```

### 7️⃣ Create Admin User (1 minute)

```bash
python manage.py createsuperuser
# Enter: username, email, password
```

### 8️⃣ Start Services (3 minutes)

**Open 4 separate terminal windows:**

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Django
python manage.py runserver

# Terminal 3: Start Celery Worker
celery -A your_project worker -l info

# Terminal 4: Start Celery Beat (scheduler)
celery -A your_project beat -l info
```

✅ **System is now running!**

---

## 🎯 Quick Test

### Test 1: Create API Connection (Admin)

```python
import requests

# Login as admin
response = requests.post('http://localhost:8000/api/auth/token/', json={
    'username': 'admin',
    'password': 'your_password'
})
admin_token = response.json()['token']

# Create Google Classroom connection
response = requests.post('http://localhost:8000/api/external-connections/', 
    json={
        'name': 'My School Google Classroom',
        'system_type': 'google_classroom',
        'base_url': 'https://classroom.googleapis.com',
        'api_key': 'YOUR_GOOGLE_API_KEY',
        'is_active': True,
        'fetch_grades': True,
        'fetch_attendance': False,
        'fetch_assignments': True,
        'sync_frequency': 60,
        'rate_limit_per_hour': 1000
    },
    headers={'Authorization': f'Token {admin_token}'}
)

print("Connection created:", response.json())
```

### Test 2: Test Connection

```python
connection_id = response.json()['id']

response = requests.post(
    f'http://localhost:8000/api/external-connections/{connection_id}/test_connection/',
    headers={'Authorization': f'Token {admin_token}'}
)

print("Connection test:", response.json())
```

### Test 3: Manual Sync

```python
response = requests.post(
    f'http://localhost:8000/api/external-connections/{connection_id}/sync_now/',
    headers={'Authorization': f'Token {admin_token}'}
)

print("Sync started:", response.json())
```

---

## 👥 Create Test Users

### Django Admin

```bash
python manage.py shell
```

```python
from django.contrib.auth.models import User
from your_app.django_models import StudentProfile

# Create student
student_user = User.objects.create_user(
    username='john_student',
    email='john@school.edu',
    password='password123',
    first_name='John',
    last_name='Doe'
)

student_profile = StudentProfile.objects.create(
    user=student_user,
    grade_level=10,
    enrollment_year=2023
)

# Create teacher (just give staff status)
teacher_user = User.objects.create_user(
    username='jane_teacher',
    email='jane@school.edu',
    password='password123',
    first_name='Jane',
    last_name='Smith',
    is_staff=True
)

print("Users created!")
```

---

## 🧪 Test Privacy Controls

### Student Access (Can only see own data)

```python
# Login as student
response = requests.post('http://localhost:8000/api/auth/token/', json={
    'username': 'john_student',
    'password': 'password123'
})
student_token = response.json()['token']

# View own prediction ✅
response = requests.get(
    'http://localhost:8000/api/student-predictions/latest/',
    headers={'Authorization': f'Token {student_token}'}
)
print("Student's prediction:", response.json())

# Try to view all predictions ❌ (will fail)
response = requests.get(
    'http://localhost:8000/api/teacher-predictions/',
    headers={'Authorization': f'Token {student_token}'}
)
print("Status:", response.status_code)  # 403 Forbidden
```

### Teacher Access (Can see all students)

```python
# Login as teacher
response = requests.post('http://localhost:8000/api/auth/token/', json={
    'username': 'jane_teacher',
    'password': 'password123'
})
teacher_token = response.json()['token']

# View at-risk students ✅
response = requests.get(
    'http://localhost:8000/api/teacher-predictions/at_risk_students/',
    headers={'Authorization': f'Token {teacher_token}'}
)
print("At-risk students:", response.json())

# View class overview ✅
response = requests.get(
    'http://localhost:8000/api/teacher-predictions/class_overview/',
    headers={'Authorization': f'Token {teacher_token}'}
)
print("Class overview:", response.json())
```

---

## 📊 Monitor System

### Check Sync Status

```python
response = requests.get(
    'http://localhost:8000/api/data-sync/sync_status/',
    headers={'Authorization': f'Token {admin_token}'}
)
print("Sync status:", response.json())
```

### View Sync Logs

```python
response = requests.get(
    'http://localhost:8000/api/data-sync/recent_logs/?limit=10',
    headers={'Authorization': f'Token {admin_token}'}
)
print("Recent logs:", response.json())
```

### View Audit Logs (Compliance)

```python
response = requests.get(
    'http://localhost:8000/api/privacy/access_logs/?days=7',
    headers={'Authorization': f'Token {admin_token}'}
)
print("Access logs:", response.json())
```

---

## 🎨 Frontend Integration

### React Example

```javascript
import React, { useEffect, useState } from 'react';

function StudentDashboard() {
    const [prediction, setPrediction] = useState(null);
    const token = localStorage.getItem('token');

    useEffect(() => {
        fetch('http://localhost:8000/api/student-predictions/latest/', {
            headers: {
                'Authorization': `Token ${token}`
            }
        })
        .then(response => response.json())
        .then(data => setPrediction(data));
    }, []);

    if (!prediction) return <div>Loading...</div>;

    return (
        <div className="dashboard">
            <h1>Your Predicted Grade</h1>
            <div className="prediction-card">
                <h2>{prediction.predicted_grade}%</h2>
                <p>Confidence: {(prediction.confidence_score * 100).toFixed(1)}%</p>
                <p>Risk Level: {prediction.risk_level}</p>
                <p>Predicted GPA: {prediction.predicted_gpa}</p>
            </div>

            <div className="key-factors">
                <h3>Key Factors</h3>
                {Object.entries(prediction.key_factors).map(([factor, importance]) => (
                    <div key={factor}>
                        <span>{factor}</span>
                        <div className="progress-bar">
                            <div style={{width: `${importance * 100}%`}}></div>
                        </div>
                    </div>
                ))}
            </div>
        </div>
    );
}
```

### Vue Example

```vue
<template>
    <div class="dashboard">
        <h1>Your Predicted Grade</h1>
        <div v-if="prediction" class="prediction-card">
            <h2>{{ prediction.predicted_grade }}%</h2>
            <p>Confidence: {{ (prediction.confidence_score * 100).toFixed(1) }}%</p>
            <p>Risk Level: {{ prediction.risk_level }}</p>
        </div>
    </div>
</template>

<script>
export default {
    data() {
        return {
            prediction: null
        }
    },
    async mounted() {
        const response = await fetch('http://localhost:8000/api/student-predictions/latest/', {
            headers: {
                'Authorization': `Token ${localStorage.getItem('token')}`
            }
        });
        this.prediction = await response.json();
    }
}
</script>
```

---

## 🔧 Troubleshooting

### Issue: Connection test fails

**Solution:**
```python
# Check connection details
connection = ExternalSystemConnection.objects.get(id=1)
print(f"URL: {connection.base_url}")
print(f"Type: {connection.system_type}")
print(f"Active: {connection.is_active}")

# Try decrypting API key
print(f"Key length: {len(connection.decrypt_api_key())}")
```

### Issue: Sync not running automatically

**Solution:**
```bash
# Check Celery Beat is running
celery -A your_project beat -l info

# Check scheduled tasks
python manage.py shell
>>> from celery.schedules import crontab
>>> print(settings.CELERY_BEAT_SCHEDULE)
```

### Issue: Student can't see predictions

**Solution:**
```python
# Check student profile exists
user = User.objects.get(username='john_student')
profile = StudentProfile.objects.get(user=user)

# Check predictions
predictions = PredictionHistory.objects.filter(student=profile)
print(f"Found {predictions.count()} predictions")
```

### Issue: Redis connection refused

**Solution:**
```bash
# Start Redis
redis-server

# Test connection
redis-cli ping  # Should return "PONG"
```

---

## 📚 Next Steps

1. ✅ **Setup Complete** - System is running
2. ✅ **Create Connections** - Add your school's systems
3. ✅ **Map Students** - Link external IDs to internal students
4. ✅ **Test Sync** - Run manual sync
5. ✅ **Enable Auto-Sync** - Let Celery handle it
6. ✅ **Build Frontend** - Create student/teacher dashboards
7. ✅ **Monitor** - Check logs and predictions

---

## 🎓 Learning Resources

- **Django Docs**: https://docs.djangoproject.com/
- **Django REST Framework**: https://www.django-rest-framework.org/
- **Celery Docs**: https://docs.celeryproject.org/
- **Redis Docs**: https://redis.io/docs/

---

## 📝 Checklist

Before going live:

- [ ] Generate unique encryption key
- [ ] Set up HTTPS (SSL certificate)
- [ ] Configure proper database backups
- [ ] Set up monitoring (Sentry, New Relic)
- [ ] Enable email/SMS notifications
- [ ] Test all permissions thoroughly
- [ ] Review audit logs
- [ ] Create user documentation
- [ ] Train teachers and admins
- [ ] Test with small group first

---

## 🎉 You're Done!

**Your AI student prediction system with external integration is now running!**

Visit:
- Admin: http://localhost:8000/admin/
- API: http://localhost:8000/api/

**Documentation:**
- EXTERNAL_INTEGRATION_GUIDE.md - Full guide
- ARCHITECTURE_DIAGRAM.md - System architecture
- FEATURE_SUMMARY.md - Complete features

**Need help?** Check the troubleshooting section or documentation files.

**Happy coding! 🚀**
