# AI Student Grade Prediction System - React Frontend

## 🚀 Complete Setup & Running Guide

### Project Structure
```
.
├── backend/              # Flask API & Django backend
├── frontend/             # React application
├── docs/                 # Documentation
└── tests/                # Test files
```

---

## 📦 Installation

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** and **npm**
- **PostgreSQL** (optional, for production)
- **Redis** (optional, for caching)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create Python virtual environment:**
   ```bash
   python -m venv venv
   ```

3. **Activate virtual environment:**
   - **Windows PowerShell:**
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - **Windows CMD:**
     ```cmd
     venv\Scripts\activate.bat
     ```
   - **Linux/Mac:**
     ```bash
     source venv/bin/activate
     ```

4. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Set environment variables (optional):**
   ```bash
   # Create .env file in backend/
   SECRET_KEY=your-secret-key-here
   DATABASE_URL=postgresql://user:password@localhost/dbname
   REDIS_URL=redis://localhost:6379/0
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd ../frontend
   ```

2. **Install Node.js dependencies:**
   ```bash
   npm install
   ```

---

## ▶️ Running the Application

### Start Backend (Flask API)

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Activate virtual environment** (if not already activated):
   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

3. **Run Flask server:**
   ```bash
   python dashboard_app.py
   ```

   The backend API will start at: **http://localhost:5000**

### Start Frontend (React)

1. **Open a NEW terminal/PowerShell window**

2. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

3. **Start development server:**
   ```bash
   npm run dev
   ```

   The React app will start at: **http://localhost:3000**

4. **Open your browser:**
   Navigate to **http://localhost:3000**

---

## 🎯 Using the System

### 1. Dashboard (Home Page)
- View model accuracy, sample size, and key metrics
- Quick actions to test accuracy or make predictions
- Model information and grade distribution chart

### 2. Accuracy Testing
- Configure test parameters (sample size, random state, test size)
- Run comprehensive accuracy tests
- View metrics: Accuracy, MAE, RMSE, R² Score
- Analyze feature importance, error distribution, and prediction scatter plots

### 3. Grade Predictions
- Enter student data (10 features):
  - Attendance rate
  - Study hours per week
  - Previous grade
  - Participation score
  - Assignment completion
  - Quiz average
  - Extracurricular hours
  - Family support score
  - Sleep hours per night
  - Internet access
- Get instant predictions with confidence scores
- View feature impact and explanations

### 4. How to Use
- Complete guide to using the system
- Feature explanations
- Best practices
- Privacy & security information

### 5. Technical Documentation
- System architecture
- Machine learning details
- API endpoints
- Security features
- Performance metrics

---

## 🧪 Testing

### Run Accuracy Test
1. Go to **Accuracy Test** page
2. Configure parameters:
   - Sample Size: 100-10,000 (default: 100)
   - Random State: any integer (default: 42)
   - Test Size: 10-50% (default: 20%)
3. Click **"Run Accuracy Test"**
4. View results and visualizations

### Make a Prediction
1. Go to **Predictions** page
2. Enter student data in the form
3. Click **"Predict Grade"**
4. View predicted grade, confidence, and explanation

---

## 📊 API Endpoints

### Test Accuracy
```
POST /api/test-accuracy
Content-Type: application/json

{
  "sample_size": 100,
  "random_state": 42,
  "test_size": 0.2
}
```

### Predict Single Student
```
POST /api/predict-single
Content-Type: application/json

{
  "attendance_rate": 85,
  "study_hours_per_week": 15,
  "previous_grade": 75,
  "participation_score": 70,
  "assignment_completion": 80,
  "quiz_average": 75,
  "extracurricular_hours": 5,
  "family_support_score": 8,
  "sleep_hours_per_night": 7,
  "internet_access": 1
}
```

### Get Model Stats
```
GET /api/model-stats
```

---

## 🛠️ Development

### Frontend Development
```bash
cd frontend
npm run dev      # Start development server
npm run build    # Build for production
npm run preview  # Preview production build
npm run lint     # Run ESLint
```

### Backend Development
```bash
cd backend
python dashboard_app.py  # Run Flask development server
```

---

## 🔧 Troubleshooting

### Backend Issues

**Problem:** `ModuleNotFoundError: No module named 'flask_cors'`
```bash
pip install flask-cors
```

**Problem:** `ModuleNotFoundError: No module named 'prediction_engine'`
- Ensure you're in the `backend/` directory
- Check that `prediction_engine.py` exists

**Problem:** Port 5000 already in use
```bash
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F

# Linux/Mac
lsof -ti:5000 | xargs kill -9
```

### Frontend Issues

**Problem:** `npm install` fails
```bash
# Clear npm cache
npm cache clean --force
rm -rf node_modules package-lock.json
npm install
```

**Problem:** Port 3000 already in use
- Vite will automatically use next available port (3001, 3002, etc.)
- Or manually kill process using port 3000

**Problem:** CORS errors
- Ensure backend is running on port 5000
- Check CORS configuration in `dashboard_app.py`

---

## 🌐 Production Deployment

### Build Frontend
```bash
cd frontend
npm run build
```
This creates a `dist/` folder with optimized production build.

### Serve Frontend with Backend
Update Flask to serve React build:
```python
from flask import send_from_directory

@app.route('/')
def serve_react():
    return send_from_directory('../frontend/dist', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    return send_from_directory('../frontend/dist', path)
```

### Environment Variables
Set these in production:
- `SECRET_KEY`: Strong random key
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `FLASK_ENV`: production

---

## 📝 File Organization

```
AI for School Management System/
│
├── backend/
│   ├── dashboard_app.py           # Flask API server
│   ├── prediction_engine.py       # ML prediction engine
│   ├── django_models.py           # Django ORM models
│   ├── audit_logging.py           # Audit & logging
│   ├── rbac_abac.py               # Authorization
│   ├── transparency_ui.py         # Transparency layer
│   ├── transparency_api_views.py  # API views
│   ├── api_views_rbac.py          # RBAC API views
│   ├── requirements.txt           # Python dependencies
│   └── venv/                      # Virtual environment
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── Layout.jsx         # Main layout with sidebar
│   │   │   ├── Sidebar.jsx        # Navigation sidebar
│   │   │   └── StatCard.jsx       # Reusable stat card
│   │   ├── pages/
│   │   │   ├── Dashboard.jsx      # Home page
│   │   │   ├── AccuracyTest.jsx   # Accuracy testing
│   │   │   ├── Predictions.jsx    # Prediction form
│   │   │   ├── HowToUse.jsx       # User guide
│   │   │   └── TechnicalDocs.jsx  # Technical docs
│   │   ├── services/
│   │   │   └── api.js             # API service layer
│   │   ├── App.jsx                # Main React component
│   │   ├── main.jsx               # React entry point
│   │   └── index.css              # Global styles
│   ├── index.html                 # HTML entry point
│   ├── package.json               # Node dependencies
│   ├── vite.config.js             # Vite configuration
│   ├── tailwind.config.js         # Tailwind CSS config
│   └── postcss.config.js          # PostCSS config
│
├── docs/
│   ├── AI_STUDENT_PREDICTION_SYSTEM.md
│   ├── MATHEMATICAL_MODEL.md
│   ├── DATA_REQUIREMENTS.md
│   ├── CHUNK1_IMPLEMENTATION_GUIDE.md
│   ├── CHUNK2_IMPLEMENTATION_GUIDE.md
│   ├── CHUNK3_IMPLEMENTATION_GUIDE.md
│   └── CHUNK6_IMPLEMENTATION_GUIDE.md
│
└── tests/
    └── (test files here)
```

---

## ✨ Features

### Dashboard
- ✅ Real-time model statistics
- ✅ Quick action buttons
- ✅ Model information table
- ✅ Grade distribution chart
- ✅ System features showcase

### Accuracy Testing
- ✅ Configurable test parameters
- ✅ Comprehensive metrics (Accuracy, MAE, RMSE, R²)
- ✅ Feature importance chart
- ✅ Error distribution visualization
- ✅ Predictions vs actual scatter plot
- ✅ Best/worst predictions tables

### Predictions
- ✅ 10-feature input form
- ✅ Real-time grade predictions
- ✅ Confidence scores
- ✅ Feature impact visualization
- ✅ Detailed explanations

### Documentation
- ✅ Complete user guide
- ✅ Technical documentation
- ✅ API reference
- ✅ Security information

---

## 🎨 Technology Stack

### Frontend
- **React 18.2.0** - UI framework
- **React Router 6.20.0** - Client-side routing
- **Vite 5.0.8** - Build tool & dev server
- **Tailwind CSS 3.3.6** - Utility-first styling
- **Chart.js 4.4.0** - Data visualizations
- **Axios 1.6.2** - HTTP client
- **Lucide React** - Icon library

### Backend
- **Flask 3.0+** - Web framework
- **Flask-CORS** - CORS support
- **scikit-learn** - Machine learning
- **pandas & numpy** - Data processing
- **Django 5.2.7** - Full-stack framework (optional)

---

## 🔒 Security Features

- ✅ CORS configured for frontend-backend communication
- ✅ JWT authentication (when enabled)
- ✅ AES-256 encryption for sensitive data
- ✅ RBAC/ABAC authorization
- ✅ Audit logging
- ✅ FERPA & GDPR compliance

---

## 📞 Support

For questions or issues:
1. Check the **How to Use** page in the application
2. Review the **Technical Documentation**
3. Check this README troubleshooting section

---

## 🚀 Quick Start Summary

```bash
# Terminal 1 - Backend
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python dashboard_app.py

# Terminal 2 - Frontend
cd frontend
npm install
npm run dev

# Open browser: http://localhost:3000
```

---

**Built with ❤️ for AI-powered education**
