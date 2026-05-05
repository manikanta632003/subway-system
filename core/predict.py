import pandas as pd
import pickle
import os
from datetime import datetime
from core.features import create_features
from utils.stations import STATION_MULTIPLIER

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Auto-train models if pkl files are missing (e.g. first run on Streamlit Cloud)
_rf_path = os.path.join(BASE_DIR, "models", "rf.pkl")
_lr_path = os.path.join(BASE_DIR, "models", "lr.pkl")

if not os.path.exists(_rf_path) or not os.path.exists(_lr_path):
    from core.train import rf as _rf_trained, lr as _lr_trained
    rf = _rf_trained
    lr = _lr_trained
else:
    rf = pickle.load(open(_rf_path, "rb"))
    lr = pickle.load(open(_lr_path, "rb"))

df = pd.read_csv(os.path.join(BASE_DIR, "data", "subway.csv"))
df['date'] = pd.to_datetime(df['date'])

def predict(date):
    today = pd.to_datetime(datetime.today().date())

    if date < today:
        row = df[df['date'] == date]

        if not row.empty:
            return int(row['ridership'].values[0]), "actual"
        else:
            return int(df['ridership'].mean()), "estimated"
    
    features = create_features(date)
    rf_val = rf.predict(features)[0]
    lr_val = lr.predict(features)[0]
    base_pred = (rf_val + lr_val) / 2

    return int(base_pred), "predicted"
