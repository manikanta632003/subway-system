import pandas as pd
import numpy as np
import pickle
import os
from datetime import datetime
from core.features import create_prediction_features, ALL_STATIONS

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ── Load models (auto-train if missing) ──────────────────────────────────────
_models_dir = os.path.join(BASE_DIR, "models")
_xgb_path = os.path.join(_models_dir, "xgb.pkl")
_rf_path  = os.path.join(_models_dir, "rf.pkl")
_lr_path  = os.path.join(_models_dir, "lr.pkl")
_cols_path = os.path.join(_models_dir, "feature_cols.pkl")

if not os.path.exists(_xgb_path) or not os.path.exists(_rf_path) or not os.path.exists(_lr_path):
    print("[AUTO] Model files not found — training models (this may take a minute)...")
    from core.train import train_models
    xgb, rf, lr, feature_cols = train_models()
else:
    xgb = pickle.load(open(_xgb_path, "rb"))
    rf  = pickle.load(open(_rf_path,  "rb"))
    lr  = pickle.load(open(_lr_path,  "rb"))
    feature_cols = pickle.load(open(_cols_path, "rb"))

# ── Load historical data ──────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(BASE_DIR, "data", "subway.csv"))
df['date'] = pd.to_datetime(df['date'])
df['dow']   = df['date'].dt.dayofweek   # 0=Mon … 6=Sun
df['month'] = df['date'].dt.month
df['year']  = df['date'].dt.year

# ── Pre-compute per-station lag statistics ────────────────────────────────────
_station_stats = {}
for station in ALL_STATIONS:
    sdf = df[df['station'] == station].sort_values('date')
    if len(sdf) >= 7:
        _station_stats[station] = {
            'lag_1':         float(sdf['ridership'].iloc[-1]),
            'lag_7':         float(sdf['ridership'].iloc[-7]),
            'rolling_avg_7': float(sdf['ridership'].iloc[-7:].mean()),
        }
    else:
        avg = float(sdf['ridership'].mean())
        _station_stats[station] = {'lag_1': avg, 'lag_7': avg, 'rolling_avg_7': avg}

# ── Year-over-year growth rate from historical data ───────────────────────────
def _growth_factor(target_year: int, station: str) -> float:
    """Compute YoY growth and extrapolate to target_year."""
    sdf = df[df['station'] == station]
    yearly = sdf.groupby('year')['ridership'].mean()
    if len(yearly) < 2:
        return 1.0
    # Linear regression on year → avg ridership
    years = yearly.index.values.astype(float)
    vals  = yearly.values.astype(float)
    slope = np.polyfit(years, vals, 1)
    base_year_avg = np.polyval(slope, years[-1])
    target_avg    = np.polyval(slope, float(target_year))
    if base_year_avg <= 0:
        return 1.0
    factor = target_avg / base_year_avg
    # Cap growth to ±30% of last known year to stay realistic
    return float(np.clip(factor, 0.70, 1.30))


# ── Historical pattern baseline ───────────────────────────────────────────────
def _historical_baseline(date, station: str) -> float:
    """
    Return the average ridership for the same station + day-of-week + month
    across all historical years, then apply YoY growth extrapolation.
    """
    sdf = df[(df['station'] == station) &
             (df['dow']   == date.dayofweek) &
             (df['month'] == date.month)]

    if sdf.empty:
        # Fallback: station × month average
        sdf = df[(df['station'] == station) & (df['month'] == date.month)]
    if sdf.empty:
        sdf = df[df['station'] == station]

    base = float(sdf['ridership'].mean())
    gf   = _growth_factor(date.year, station)
    return base * gf


def _ml_predict(date, station: str):
    """Run the ML ensemble on the given date/station."""
    stats = _station_stats.get(station, {
        'lag_1': 200000, 'lag_7': 200000, 'rolling_avg_7': 200000
    })
    features = create_prediction_features(
        date, station, stats['lag_1'], stats['lag_7'], stats['rolling_avg_7']
    )
    features = features[feature_cols]
    xgb_val = float(xgb.predict(features)[0])
    rf_val  = float(rf.predict(features)[0])
    lr_val  = float(lr.predict(features)[0])
    ensemble = xgb_val * 0.5 + rf_val * 0.3 + lr_val * 0.2
    return ensemble, xgb_val, rf_val, lr_val


def predict(date, station='A'):
    """
    Predict ridership for a specific date and station.
    - Past dates  → actual CSV value (or historical baseline if missing)
    - Future dates → 60% historical pattern + 40% ML ensemble
    """
    today = pd.to_datetime(datetime.today().date())

    if date < today:
        row = df[(df['date'] == date) & (df['station'] == station)]
        if not row.empty:
            return int(row['ridership'].values[0]), "actual"
        # Date not in CSV — use historical baseline
        return int(_historical_baseline(date, station)), "estimated"

    # Future date: blend historical baseline with ML ensemble
    hist  = _historical_baseline(date, station)
    ml, _, _, _ = _ml_predict(date, station)
    blended = hist * 0.60 + ml * 0.40
    return int(blended), "predicted"


def predict_with_confidence(date, station='A'):
    """
    Predict ridership with confidence interval from ensemble spread.
    Returns: (value, type, [xgb_val, rf_val, hist_val])
    """
    today = pd.to_datetime(datetime.today().date())

    if date < today:
        row = df[(df['date'] == date) & (df['station'] == station)]
        if not row.empty:
            val = int(row['ridership'].values[0])
            return val, "actual", [val, val, val]
        val = int(_historical_baseline(date, station))
        return val, "estimated", [val, val, val]

    hist = _historical_baseline(date, station)
    ml, xgb_val, rf_val, lr_val = _ml_predict(date, station)
    blended = hist * 0.60 + ml * 0.40
    return int(blended), "predicted", [xgb_val, rf_val, hist]


def get_station_stats(station):
    """Return lag stats for a station (used by insights)."""
    return _station_stats.get(station, {'rolling_avg_7': 200000})


def get_historical_data(station=None):
    """Return historical ridership data, optionally filtered by station."""
    if station:
        return df[df['station'] == station].copy()
    return df.copy()
