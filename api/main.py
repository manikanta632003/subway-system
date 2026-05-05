import sys
import os

# Ensure subway_system root is on the Python path so core/ai/auth imports work
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from core.predict import predict
from core.alerts import get_level
from ai.insights import generate_insight

app = FastAPI(title="Smart Subway Analytics API", version="1.0")

# ── CORS — allow Streamlit (or any frontend) to reach this API ──────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
df = pd.read_csv(os.path.join(BASE_DIR, "data", "subway.csv"))
df['date'] = pd.to_datetime(df['date'])

stations = df['station'].unique().tolist()


@app.get("/")
def home():
    return {"status": "running"}


@app.get("/stations")
def get_stations():
    return {"stations": stations}


@app.post("/predict-single")
def predict_single(date: str, station: str):
    if station not in stations:
        raise HTTPException(status_code=400, detail="Invalid station")

    d = pd.to_datetime(date)
    val, typ = predict(d)

    return {
        "date": date,
        "day": d.strftime("%A"),
        "station": station,
        "passengers": val,
        "level": get_level(val),
        "type": typ,
        "insight": generate_insight(val, d.strftime("%A")),
    }


@app.post("/predict-range")
def predict_range(start: str, end: str, station: str):
    if start > end:
        raise HTTPException(status_code=400, detail="Invalid range")

    if station not in stations:
        raise HTTPException(status_code=400, detail="Invalid station")

    dates = pd.date_range(start=start, end=end)

    result = []
    for d in dates:
        val, typ = predict(d)
        result.append(
            {
                "date": str(d.date()),
                "day": d.strftime("%A"),
                "station": station,
                "passengers": val,
                "level": get_level(val),
                "type": typ,
                "insight": generate_insight(val, d.strftime("%A")),
            }
        )

    return result
