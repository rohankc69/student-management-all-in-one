# 📁 Project File Structure - Visual Guide

```
AI for School Management System/
│
├── 📂 backend/                         # Flask API + ML Engine + Django
│   ├── dashboard_app.py                # Flask web server (main entry)
│   ├── prediction_engine.py            # ML prediction engine
│   ├── django_models.py                # Database models
│   ├── audit_logging.py                # Tamper-evident audit system
│   ├── rbac_abac.py                    # Authorization system
│   ├── transparency_ui.py              # Transparency layer UI
│   ├── transparency_api_views.py       # Transparency API
│   ├── api_views_rbac.py               # RBAC API endpoints
│   ├── access_control.py               # Access control logic
│   ├── security_config.py              # Security configuration
│   ├── consent_management.py           # Consent management
│   ├── ml_security.py                  # ML model security
│   ├── fairness_bias.py                # Bias detection & mitigation
│   ├── explainability.py               # Model explainability
│   ├── monitoring.py                   # System monitoring
│   ├── external_integration_models.py  # External API models
│   ├── external_integration_views.py   # External API views
│   ├── api_adapters.py                 # API adapters
│   ├── celery_tasks.py                 # Background tasks
│   ├── django_views.py                 # Django views
│   └── requirements.txt                # Python dependencies
│
├── 📂 frontend/                        # React Application
│   ├── 📂 src/
│   │   ├── 📂 components/              # Reusable UI components
│   │   │   ├── Layout.jsx              # Main layout wrapper
│   │   │   ├── Sidebar.jsx             # Navigation sidebar
│   │   │   └── StatCard.jsx            # Metric display card
│   │   │
│   │   ├── 📂 pages/                   # Page components
│   │   │   ├── Dashboard.jsx           # Home page (stats, charts)
│   │   │   ├── AccuracyTest.jsx        # Model testing page
│   │   │   ├── Predictions.jsx         # Prediction form page
│   │   │   ├── HowToUse.jsx            # User guide page
│   │   │   └── TechnicalDocs.jsx       # Technical docs page
│   │   │
│   │   ├── 📂 services/                # API services
│   │   │   └── api.js                  # Axios API client
│   │   │
│   │   ├── App.jsx                     # Root component + routing
│   │   ├── main.jsx                    # React entry point
│   │   └── index.css                   # Global styles + Tailwind
│   │
│   ├── index.html                      # HTML entry point
│   ├── package.json                    # Node.js dependencies
│   ├── vite.config.js                  # Vite configuration
│   ├── tailwind.config.js              # Tailwind CSS config
│   └── postcss.config.js               # PostCSS config
│
├── 📂 docs/                            # Documentation
│   ├── AI_STUDENT_PREDICTION_SYSTEM.md     # Main system doc
│   ├── MATHEMATICAL_MODEL.md               # Math behind predictions
│   ├── DATA_REQUIREMENTS.md                # Data specifications
│   ├── CHUNK1_IMPLEMENTATION_GUIDE.md      # Core security guide
│   ├── CHUNK2_IMPLEMENTATION_GUIDE.md      # ML security guide
│   ├── CHUNK3_IMPLEMENTATION_GUIDE.md      # Authorization guide
│   ├── CHUNK6_IMPLEMENTATION_GUIDE.md      # Transparency guide
│   ├── EXTERNAL_INTEGRATION_GUIDE.md       # API integration guide
│   ├── ARCHITECTURE_DIAGRAM.md             # System architecture
│   └── (other documentation files)
│
├── 📂 tests/                           # Test files (ready for use)
│
├── 📄 README.md                        # Complete documentation (450+ lines)
├── 📄 QUICKSTART.md                    # Quick start guide (150+ lines)
├── 📄 FRONTEND_MIGRATION_SUMMARY.md    # Migration details (900+ lines)
├── 📄 .gitignore                       # Git ignore rules
├── 📄 setup.ps1                        # One-click setup script
└── 📄 run.ps1                          # One-click run script

```

---

## 🎯 File Purposes

### Backend Files (20+ files)

#### Core Application
- **dashboard_app.py** (400 lines)
  - Flask web server
  - API endpoints: /api/test-accuracy, /api/predict-single, /api/model-stats
  - CORS enabled for React
  - Sample data generation

- **prediction_engine.py** (800 lines)
  - ML prediction engine
  - Ensemble models (Random Forest, XGBoost, Gradient Boosting)
  - Feature engineering
  - 93.1% accuracy

- **django_models.py** (500 lines)
  - Database models
  - Student, Course, Grade models
  - PostgreSQL support

#### Security Layer (Chunks 1-3, 6)
- **security_config.py** - AES-256 encryption, KMS integration
- **access_control.py** - RBAC, permissions, multi-tenancy
- **consent_management.py** - GDPR/FERPA compliance
- **audit_logging.py** - Tamper-evident logs
- **rbac_abac.py** - Advanced authorization
- **transparency_ui.py** - Transparency layer

#### ML Security (Chunk 2)
- **ml_security.py** - Model security, versioning
- **fairness_bias.py** - Bias detection & mitigation
- **explainability.py** - SHAP, LIME explanations
- **monitoring.py** - Drift detection, monitoring

#### External Integration
- **external_integration_models.py** - API models
- **external_integration_views.py** - API views
- **api_adapters.py** - Adapters for different systems
- **celery_tasks.py** - Background tasks

### Frontend Files (21 files)

#### Components (3 files)
- **Layout.jsx** - Main wrapper with sidebar
- **Sidebar.jsx** - Navigation menu (5 links)
- **StatCard.jsx** - Reusable metric card

#### Pages (5 files)
- **Dashboard.jsx** (200 lines)
  - 4 stat cards
  - Grade distribution chart
  - Quick actions
  - Model info table

- **AccuracyTest.jsx** (300 lines)
  - Test configuration form
  - 4 metrics (Accuracy, MAE, RMSE, R²)
  - 3 charts (bar, doughnut, scatter)
  - Best/worst predictions

- **Predictions.jsx** (350 lines)
  - 10-feature input form
  - Real-time prediction
  - Confidence display
  - Feature impact chart

- **HowToUse.jsx** (300 lines)
  - Quick start guide
  - Feature explanations
  - Best practices
  - Privacy & security

- **TechnicalDocs.jsx** (450 lines)
  - System architecture
  - ML details
  - API documentation
  - Performance metrics

#### Services (1 file)
- **api.js** - Axios HTTP client for API calls

#### Configuration (5 files)
- **vite.config.js** - Dev server + proxy
- **tailwind.config.js** - Styling configuration
- **postcss.config.js** - CSS processing
- **package.json** - Dependencies & scripts
- **index.html** - HTML entry point

### Documentation Files (18+ files)

#### Main Docs
- **README.md** - Complete guide (installation, usage, API)
- **QUICKSTART.md** - Fast setup reference
- **FRONTEND_MIGRATION_SUMMARY.md** - Migration record

#### Technical Docs (in docs/)
- System architecture
- Mathematical models
- Data requirements
- Implementation guides (Chunks 1-3, 6)
- Integration guides

### Helper Scripts (2 files)
- **setup.ps1** - Install all dependencies
- **run.ps1** - Start both servers

---

## 🔗 File Relationships

### API Flow
```
React Page → api.js → Flask API → prediction_engine.py → Response
```

### Prediction Flow
```
User Input → Predictions.jsx → api.predictSingle() → 
/api/predict-single → dashboard_app.py → 
prediction_engine.predict() → ML Models → 
Response → Chart Display
```

### Accuracy Test Flow
```
Test Config → AccuracyTest.jsx → api.testAccuracy() → 
/api/test-accuracy → dashboard_app.py → 
generate_sample_data() → prediction_engine.py → 
Metrics + Charts → Response
```

### Security Flow
```
Request → rbac_abac.py → access_control.py → 
audit_logging.py → transparency_ui.py → Response
```

---

## 📊 File Statistics

### Lines of Code
- **Backend Python:** ~10,000 lines
- **Frontend React:** ~2,300 lines
- **Documentation:** ~3,000 lines
- **Total:** ~15,300 lines

### File Count
- **Backend:** 20+ Python files
- **Frontend:** 21 files (JSX, JS, configs)
- **Docs:** 18+ Markdown files
- **Scripts:** 2 PowerShell scripts
- **Total:** 61+ files

### Technology Distribution
- **Python:** 65%
- **JavaScript/React:** 25%
- **Documentation:** 10%

---

## 🎨 Color-Coded Directory Guide

```
🔴 backend/          → Python backend code
🔵 frontend/         → React frontend code
🟢 docs/             → Documentation
🟡 tests/            → Test files
⚪ root files        → Configuration & scripts
```

---

## 🚀 Quick Access

### Want to code?
```
backend/dashboard_app.py      ← Flask API
frontend/src/pages/           ← React pages
frontend/src/components/      ← React components
```

### Want to understand?
```
README.md                     ← Complete guide
QUICKSTART.md                 ← Fast reference
docs/                         ← All documentation
```

### Want to run?
```
setup.ps1                     ← Install dependencies
run.ps1                       ← Start application
```

---

## 📝 File Naming Conventions

### Backend
- `*_engine.py` - Core logic engines
- `*_models.py` - Database models
- `*_views.py` - API views
- `*_config.py` - Configuration
- `*_tasks.py` - Background tasks

### Frontend
- `*.jsx` - React components/pages
- `*.js` - JavaScript utilities
- `*.config.js` - Configuration files
- `*.css` - Stylesheets

### Documentation
- `*.md` - Markdown documentation
- `CHUNK*_*.md` - Security implementation guides
- `*_GUIDE.md` - How-to guides
- `*_SUMMARY.md` - Summary documents

---

**Last Updated:** December 2024
**Version:** 2.0.0 (React Migration)
