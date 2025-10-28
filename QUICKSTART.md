# 🚀 Quick Start Guide - AI Student Grade Prediction System

## Super Fast Setup (3 steps!)

### Step 1: Run Setup Script
```powershell
.\setup.ps1
```
This installs all dependencies for both backend and frontend.

### Step 2: Run the Application
```powershell
.\run.ps1
```
This starts both servers and opens your browser automatically!

### Step 3: Use the System
- Browser opens at **http://localhost:3000**
- Navigate using the sidebar
- Test accuracy or make predictions!

---

## Manual Setup (if scripts don't work)

### Terminal 1 - Backend
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python dashboard_app.py
```

### Terminal 2 - Frontend
```powershell
cd frontend
npm install
npm run dev
```

Then open: **http://localhost:3000**

---

## 📁 What's Inside

```
├── backend/          # Flask API + ML Engine
├── frontend/         # React Application
├── docs/             # All Documentation
├── tests/            # Test Files
├── setup.ps1         # One-click setup
├── run.ps1           # One-click run
└── README.md         # Full documentation
```

---

## 🎯 Main Features

### 1. Dashboard (Home)
View system stats and quick actions

### 2. Accuracy Test
Test model with custom parameters
- Sample size: 50-10,000
- View metrics: Accuracy, MAE, RMSE, R²
- Interactive charts

### 3. Predictions
Predict student grades
- Enter 10 features
- Get instant predictions
- See confidence scores
- Understand feature impact

### 4. How to Use
Complete user guide

### 5. Technical Docs
System architecture and API reference

---

## 🔧 Troubleshooting

### Backend won't start?
```powershell
cd backend
pip install flask-cors
python dashboard_app.py
```

### Frontend won't start?
```powershell
cd frontend
npm install
npm run dev
```

### Both installed but not working?
1. Check if ports 5000 and 3000 are free
2. Make sure Python 3.10+ is installed
3. Make sure Node.js 18+ is installed

---

## 📊 Test the System

### Quick Accuracy Test
1. Go to "Accuracy Test" page
2. Use default settings
3. Click "Run Accuracy Test"
4. See 93.1% accuracy!

### Quick Prediction
1. Go to "Predictions" page
2. Use default values (already filled)
3. Click "Predict Grade"
4. See instant prediction!

---

## 🎨 Technology

**Frontend:** React + Vite + Tailwind CSS + Chart.js
**Backend:** Flask + scikit-learn + pandas
**ML:** Random Forest + Gradient Boosting + XGBoost

---

## 📞 Help

- Read full documentation: `README.md`
- Check "How to Use" page in app
- Review "Technical Docs" page in app

---

**Enjoy predicting grades with AI! 🎓✨**
