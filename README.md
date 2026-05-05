# 🚇 Smart Subway Analytics System

A production-style **hybrid decision-support system** for subway ridership analysis and forecasting.

---

## 🧠 Architecture

```
Dataset (past) → Actual values
ML Models      → Future predictions (Random Forest + Linear Regression ensemble)
FastAPI        → REST API layer
Streamlit      → Interactive dashboard
Auth           → Basic access control
Multi-station  → Scalable across stations
```

---

## 📁 Project Structure

```
subway_system/
├── data/           subway.csv
├── models/         rf.pkl, lr.pkl  (generated after training)
├── auth/           auth.py
├── core/           train.py, predict.py, features.py, alerts.py
├── ai/             insights.py
├── api/            main.py
├── dashboard/      app.py
├── requirements.txt
└── README.md
```

---

## ▶️ Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Train models
```bash
cd subway_system
python core/train.py
```

### 3. Start API (keep this terminal open)
```bash
cd subway_system
uvicorn api.main:app --reload
```
API docs → http://127.0.0.1:8000/docs

### 4. Start Dashboard (new terminal)
```bash
cd subway_system
streamlit run dashboard/app.py
```
Dashboard → http://localhost:8501

---

## 🔐 Login Credentials

| Username | Password |
|----------|----------|
| admin    | 1234     |
| user     | 1234     |

---

## 📊 Data Format

```csv
date,station,ridership
2026-05-01,A,3000
2026-05-01,B,2000
```

---

## 🚦 Alert Levels

| Level      | Passengers      |
|------------|-----------------|
| Low Alert  | < 2,000         |
| Normal     | 2,000 – 4,999   |
| High Alert | ≥ 5,000         |

---

## 🔗 API Endpoints

| Method | Endpoint          | Description              |
|--------|-------------------|--------------------------|
| GET    | `/`               | Health check             |
| GET    | `/stations`       | List all stations        |
| POST   | `/predict-single` | Single date prediction   |
| POST   | `/predict-range`  | Date range predictions   |
