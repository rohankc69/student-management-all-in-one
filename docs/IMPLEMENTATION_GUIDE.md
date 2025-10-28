# 🚀 Implementation Guide
## AI Student Performance Prediction System for EduManage

---

## 📋 Prerequisites

### Required Software
- Python 3.11 or higher
- PostgreSQL 14+ (for production) or SQLite (for development)
- Node.js 18+ and npm (for frontend)
- Git
- Virtual environment tool (venv)

### Required Knowledge
- Django REST Framework
- Machine Learning basics
- React/TypeScript (for frontend integration)

---

## 🔧 Step-by-Step Installation

### 1. Environment Setup

```powershell
# Navigate to your project directory
cd "C:\Users\kcroh\OneDrive\Desktop\AI for School Management System"

# Create Python virtual environment
python -m venv .venv

# Activate virtual environment (Windows PowerShell)
.\.venv\Scripts\Activate

# Upgrade pip
python -m pip install --upgrade pip
```

### 2. Install Dependencies

```powershell
# Install base requirements (your existing dependencies)
pip install -r requirements.txt

# Install AI-specific requirements
pip install -r requirements_ai.txt

# If you encounter any errors, install individually:
pip install tensorflow==2.15.0
pip install xgboost==2.0.0
pip install lightgbm==4.1.0
pip install scikit-learn==1.3.0
pip install shap==0.43.0
pip install pandas==2.1.0
pip install numpy==1.24.0
pip install celery==5.3.0
pip install redis==5.0.0
```

### 3. Create Django App

```powershell
# Create new Django app for AI functionality
python manage.py startapp ai_prediction

# Or manually create the directory structure:
mkdir ai_prediction
mkdir ai_prediction\migrations
mkdir ai_prediction\management
mkdir ai_prediction\management\commands
```

### 4. Copy Files to Django App

```powershell
# Copy the model definitions
copy django_models.py ai_prediction\models.py

# Copy the views
copy django_views.py ai_prediction\views.py

# Copy the prediction engine
copy prediction_engine.py ai_prediction\prediction_engine.py
```

### 5. Update Django Settings

Edit your `settings.py`:

```python
# Add to INSTALLED_APPS
INSTALLED_APPS = [
    # ... existing apps ...
    'ai_prediction',  # Add this line
]

# Add Celery configuration (for background tasks)
CELERY_BROKER_URL = 'redis://localhost:6379/0'
CELERY_RESULT_BACKEND = 'redis://localhost:6379/0'
CELERY_ACCEPT_CONTENT = ['json']
CELERY_TASK_SERIALIZER = 'json'
CELERY_RESULT_SERIALIZER = 'json'
```

### 6. Create URL Routing

Create `ai_prediction/urls.py`:

```python
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import PredictionViewSet, RecommendationViewSet, AlertViewSet

router = DefaultRouter()
router.register(r'predictions', PredictionViewSet, basename='prediction')
router.register(r'recommendations', RecommendationViewSet, basename='recommendation')
router.register(r'alerts', AlertViewSet, basename='alert')

urlpatterns = [
    path('', include(router.urls)),
]
```

Update your main `urls.py`:

```python
urlpatterns = [
    # ... existing patterns ...
    path('api/ai/', include('ai_prediction.urls')),
]
```

### 7. Database Migration

```powershell
# Create migrations for new models
python manage.py makemigrations ai_prediction

# Apply migrations
python manage.py migrate ai_prediction

# Apply all migrations
python manage.py migrate
```

### 8. Create Directory Structure

```powershell
# Create directories for models and data
mkdir models
mkdir data
mkdir data\training
mkdir data\validation
mkdir data\test
mkdir logs
```

### 9. Install Redis (for Celery)

**Option A: Using Windows Subsystem for Linux (WSL)**
```bash
# In WSL terminal
sudo apt update
sudo apt install redis-server
sudo service redis-server start
```

**Option B: Using Docker**
```powershell
# Pull and run Redis container
docker run -d -p 6379:6379 redis:latest
```

**Option C: Download Windows Binary**
- Download from: https://github.com/microsoftarchive/redis/releases
- Extract and run `redis-server.exe`

---

## 📊 Data Collection & Preparation

### 1. Ensure Existing Data is Available

Your system should already have:
- Student records
- Grade history
- Attendance records
- Class information

### 2. Create AI-Specific Data Collection

Create a management command: `ai_prediction/management/commands/collect_training_data.py`

```python
from django.core.management.base import BaseCommand
from ai_prediction.prediction_engine import FeatureEngineering
from admin_api.models import Student, Grade, Attendance
import pandas as pd

class Command(BaseCommand):
    help = 'Collect and prepare training data for AI models'
    
    def handle(self, *args, **options):
        # Collect historical data
        students = Student.objects.filter(is_active=True)
        
        data = []
        for student in students:
            grades = Grade.objects.filter(student=student)
            # ... collect features ...
            data.append(features)
        
        # Save to CSV
        df = pd.DataFrame(data)
        df.to_csv('data/training/historical_data.csv', index=False)
        
        self.stdout.write(self.style.SUCCESS('Training data collected'))
```

Run the command:
```powershell
python manage.py collect_training_data
```

---

## 🧠 Model Training

### 1. Create Training Script

Create `ai_prediction/management/commands/train_models.py`:

```python
from django.core.management.base import BaseCommand
from ai_prediction.prediction_engine import PredictionEngine
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split

class Command(BaseCommand):
    help = 'Train AI prediction models'
    
    def handle(self, *args, **options):
        self.stdout.write('Loading training data...')
        
        # Load data
        df = pd.read_csv('data/training/historical_data.csv')
        
        # Prepare features and target
        X = df.drop(['target_score', 'student_id'], axis=1).values
        y = df['target_score'].values
        
        # Split data
        X_train, X_val, y_train, y_val = train_test_split(
            X, y, test_size=0.15, random_state=42
        )
        
        self.stdout.write('Training models...')
        
        # Initialize and train engine
        engine = PredictionEngine(model_version="v2.1.0")
        engine.train_models(X_train, y_train, X_val, y_val)
        
        # Save models
        engine.save_models(path='models/')
        
        self.stdout.write(self.style.SUCCESS('Models trained and saved!'))
```

### 2. Run Training

```powershell
# This will take several hours depending on data size
python manage.py train_models
```

---

## 🧪 Testing the System

### 1. Create Test Script

Create `test_ai_system.py`:

```python
import requests
import json

# Your API base URL
API_BASE = "http://localhost:8000"

# Login to get JWT token
def get_token():
    response = requests.post(f"{API_BASE}/api/auth/token/", {
        "username": "admin",
        "password": "admin123"
    })
    return response.json()['access']

# Test prediction
def test_prediction():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}
    
    response = requests.post(
        f"{API_BASE}/api/ai/predictions/predict/next-score/",
        headers=headers,
        json={
            "student_id": 1,
            "subject_id": 1
        }
    )
    
    print("Prediction Response:")
    print(json.dumps(response.json(), indent=2))

if __name__ == "__main__":
    test_prediction()
```

Run test:
```powershell
python test_ai_system.py
```

### 2. Test via Django Shell

```powershell
python manage.py shell
```

```python
from ai_prediction.prediction_engine import PredictionEngine, StudentFeatures
from datetime import datetime

# Create test features
features = StudentFeatures(
    previous_scores=[85, 88, 82, 90, 87],
    assignment_grades=[90, 85, 88],
    quiz_scores=[78, 85],
    cumulative_gpa=3.45,
    class_rank_percentile=72.5,
    attendance_percentage=92.5,
    recent_attendance=95.0,
    participation_score=8.5,
    engagement_level=7.8,
    daily_study_time=3.5,
    study_consistency=8.2,
    homework_completion_rate=95.0,
    stress_level=5.5,
    motivation_score=8.0,
    confidence_level=7.5,
    subject_difficulty=7.0,
    teacher_grading_pattern=82.5,
    class_average=81.3,
    learning_style='visual',
    student_id=1,
    subject_id=1,
    timestamp=datetime.now()
)

# Load engine and predict
engine = PredictionEngine()
engine.load_models(path='models/')
result = engine.predict(features)

print(f"Predicted Score: {result.predicted_score}")
print(f"Confidence: {result.confidence}")
```

---

## 🌐 Frontend Integration

### 1. Create API Service (TypeScript)

Create `frontend/src/services/aiService.ts`:

```typescript
import axios from 'axios';

const API_BASE = process.env.VITE_API_BASE || 'http://localhost:8000';

export interface PredictionResponse {
  prediction_id: string;
  student_id: number;
  predicted_score: number;
  confidence: number;
  confidence_interval: {
    lower: number;
    upper: number;
  };
  recommendations: any;
  alerts: any[];
}

export const aiService = {
  // Predict next test score
  predictNextScore: async (studentId: number, subjectId: number) => {
    const response = await axios.post<PredictionResponse>(
      `${API_BASE}/api/ai/predictions/predict/next-score/`,
      { student_id: studentId, subject_id: subjectId }
    );
    return response.data;
  },

  // Get prediction history
  getPredictionHistory: async (studentId: number) => {
    const response = await axios.get(
      `${API_BASE}/api/ai/predictions/${studentId}/history/`
    );
    return response.data;
  },

  // Get study plan
  getStudyPlan: async (studentId: number) => {
    const response = await axios.get(
      `${API_BASE}/api/ai/recommendations/${studentId}/study-plan/`
    );
    return response.data;
  },

  // Get alerts
  getAlerts: async (studentId: number) => {
    const response = await axios.get(
      `${API_BASE}/api/ai/alerts/?student_id=${studentId}`
    );
    return response.data;
  },
};
```

### 2. Create React Component

Create `frontend/src/components/StudentPredictions.tsx`:

```tsx
import React, { useEffect, useState } from 'react';
import { aiService } from '../services/aiService';

export const StudentPredictions: React.FC<{ studentId: number }> = ({ studentId }) => {
  const [predictions, setPredictions] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const loadPredictions = async () => {
      try {
        const data = await aiService.getPredictionHistory(studentId);
        setPredictions(data);
      } catch (error) {
        console.error('Error loading predictions:', error);
      } finally {
        setLoading(false);
      }
    };

    loadPredictions();
  }, [studentId]);

  if (loading) return <div>Loading predictions...</div>;

  return (
    <div className="predictions-container">
      <h2>AI Performance Predictions</h2>
      {predictions?.predictions.map((pred: any) => (
        <div key={pred.prediction_id} className="prediction-card">
          <h3>{pred.subject}</h3>
          <p>Predicted: {pred.predicted_value}</p>
          <p>Confidence: {(pred.confidence * 100).toFixed(1)}%</p>
          {pred.actual_value && (
            <p>Actual: {pred.actual_value} (Error: {pred.error})</p>
          )}
        </div>
      ))}
    </div>
  );
};
```

---

## 📈 Performance Monitoring

### 1. Create Monitoring Dashboard

Create `ai_prediction/management/commands/calculate_metrics.py`:

```python
from django.core.management.base import BaseCommand
from ai_prediction.models import PredictionHistory, ModelPerformanceMetric
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import numpy as np
from datetime import datetime, timedelta

class Command(BaseCommand):
    help = 'Calculate and log model performance metrics'
    
    def handle(self, *args, **options):
        # Get predictions with actual outcomes from last 30 days
        thirty_days_ago = datetime.now() - timedelta(days=30)
        
        predictions = PredictionHistory.objects.filter(
            created_at__gte=thirty_days_ago,
            actual_value__isnull=False
        )
        
        if predictions.count() < 10:
            self.stdout.write('Not enough data for metrics')
            return
        
        # Extract values
        predicted = np.array([p.predicted_value for p in predictions])
        actual = np.array([p.actual_value for p in predictions])
        
        # Calculate metrics
        mae = mean_absolute_error(actual, predicted)
        rmse = np.sqrt(mean_squared_error(actual, predicted))
        r2 = r2_score(actual, predicted)
        
        # Calculate accuracy within 10%
        errors = np.abs(predicted - actual)
        accuracy = (errors <= 10).sum() / len(errors) * 100
        
        # Save metrics
        metric = ModelPerformanceMetric.objects.create(
            model_version="v2.1.0",
            mae=mae,
            rmse=rmse,
            r2_score=r2,
            accuracy_within_10_percent=accuracy,
            n_predictions=predictions.count(),
            n_actuals=predictions.count(),
            start_date=thirty_days_ago.date(),
            end_date=datetime.now().date()
        )
        
        self.stdout.write(self.style.SUCCESS(f'Metrics calculated: MAE={mae:.2f}, R²={r2:.3f}'))
```

### 2. Schedule Regular Monitoring

Set up a Celery periodic task:

```python
# ai_prediction/tasks.py
from celery import shared_task
from django.core.management import call_command

@shared_task
def calculate_daily_metrics():
    call_command('calculate_metrics')
```

Add to Celery beat schedule:

```python
# settings.py
from celery.schedules import crontab

CELERY_BEAT_SCHEDULE = {
    'calculate-metrics-daily': {
        'task': 'ai_prediction.tasks.calculate_daily_metrics',
        'schedule': crontab(hour=2, minute=0),  # Run at 2 AM daily
    },
}
```

---

## 🔄 Continuous Model Improvement

### 1. Update Predictions with Actuals

Create `ai_prediction/management/commands/update_actuals.py`:

```python
from django.core.management.base import BaseCommand
from ai_prediction.models import PredictionHistory
from admin_api.models import Grade

class Command(BaseCommand):
    help = 'Update predictions with actual scores'
    
    def handle(self, *args, **options):
        # Get predictions without actuals
        predictions = PredictionHistory.objects.filter(
            actual_value__isnull=True,
            prediction_type='next_score'
        )
        
        updated_count = 0
        
        for pred in predictions:
            # Find corresponding grade
            grade = Grade.objects.filter(
                student=pred.student,
                subject=pred.subject,
                date_recorded__gte=pred.created_at.date()
            ).first()
            
            if grade:
                pred.actual_value = float(grade.score)
                pred.save()
                updated_count += 1
        
        self.stdout.write(
            self.style.SUCCESS(f'Updated {updated_count} predictions with actuals')
        )
```

Run regularly:
```powershell
python manage.py update_actuals
```

### 2. Automated Retraining

Create `ai_prediction/management/commands/retrain_if_needed.py`:

```python
from django.core.management.base import BaseCommand
from ai_prediction.models import ModelPerformanceMetric
from django.core.management import call_command

class Command(BaseCommand):
    help = 'Retrain models if performance degrades'
    
    def handle(self, *args, **options):
        # Get latest metric
        latest = ModelPerformanceMetric.objects.latest('calculated_at')
        
        # Check if retraining is needed
        if latest.accuracy_within_10_percent < 88.0 or latest.mae > 7.0:
            self.stdout.write(
                self.style.WARNING(
                    f'Performance degraded: Accuracy={latest.accuracy_within_10_percent}%, MAE={latest.mae}'
                )
            )
            self.stdout.write('Starting retraining...')
            
            # Trigger retraining
            call_command('collect_training_data')
            call_command('train_models')
            
            self.stdout.write(self.style.SUCCESS('Retraining complete'))
        else:
            self.stdout.write('Performance is acceptable, no retraining needed')
```

---

## 🚀 Deployment Checklist

### Development Environment
- [ ] Install all dependencies
- [ ] Set up database and run migrations
- [ ] Collect initial training data
- [ ] Train models locally
- [ ] Test predictions via API
- [ ] Set up Redis and Celery
- [ ] Test frontend integration

### Production Environment
- [ ] Set up PostgreSQL database
- [ ] Configure environment variables (.env file)
- [ ] Set DEBUG=False
- [ ] Configure ALLOWED_HOSTS
- [ ] Set up production Redis server
- [ ] Deploy Django application (Gunicorn + Nginx)
- [ ] Set up Celery workers and beat
- [ ] Configure HTTPS/SSL
- [ ] Set up model file storage (S3 or similar)
- [ ] Configure monitoring (Prometheus + Grafana)
- [ ] Set up logging (ELK stack)
- [ ] Schedule automated backups
- [ ] Implement rate limiting
- [ ] Set up CI/CD pipeline

---

## 🔐 Security Considerations

1. **Environment Variables**: Never commit `.env` files
2. **API Authentication**: All endpoints require JWT authentication
3. **Data Privacy**: Encrypt sensitive data (GDPR/FERPA compliance)
4. **Rate Limiting**: Implement API rate limits
5. **Model Security**: Protect model files from unauthorized access
6. **Input Validation**: Validate all user inputs
7. **SQL Injection**: Use Django ORM (never raw SQL)
8. **XSS Protection**: Sanitize outputs in frontend

---

## 📚 Maintenance Tasks

### Daily
- Monitor API performance and errors
- Check prediction accuracy metrics
- Review critical alerts

### Weekly
- Update predictions with actual outcomes
- Review model performance metrics
- Analyze user feedback

### Monthly
- Full model retraining (if needed)
- Backup model files and data
- Security audit
- Performance optimization review

---

## 🆘 Troubleshooting

### Common Issues

**1. TensorFlow Installation Errors**
```powershell
# Try installing specific version
pip install tensorflow==2.15.0 --upgrade

# On Windows, you may need:
pip install tensorflow-cpu==2.15.0
```

**2. Redis Connection Errors**
```powershell
# Check if Redis is running
redis-cli ping
# Should return: PONG

# If not, start Redis
redis-server
```

**3. Model Loading Errors**
```python
# Ensure model files exist
import os
print(os.listdir('models/'))

# Retrain if models are missing
python manage.py train_models
```

**4. Memory Errors During Training**
- Reduce batch size in LSTM training
- Use smaller sequence length
- Train models individually instead of all at once

**5. Prediction API Returns 500**
- Check logs: `python manage.py runserver --verbosity 3`
- Verify models are loaded: check `engine.is_trained`
- Ensure all required features are available

---

## 📞 Support Resources

- **Documentation**: See `AI_STUDENT_PREDICTION_SYSTEM.md`
- **Code Examples**: Check `prediction_engine.py`
- **API Reference**: Run `python manage.py spectacular --file schema.yml`
- **Community**: Django, TensorFlow, scikit-learn forums

---

**Happy Predicting! 🎓📊**
