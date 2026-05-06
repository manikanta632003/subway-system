"""
Train station-aware models with XGBoost, Random Forest, and Linear Regression.
Includes lag features, one-hot station encoding, train/test split, and evaluation metrics.
Saves metrics to models/metrics.json for dashboard consumption.
"""
import pandas as pd
import json
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from xgboost import XGBRegressor
import pickle
import os

from core.features import create_training_features

# Resolve path relative to this file so train.py works from any cwd
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def train_models():
    """Train all models and save to disk. Returns (xgb, rf, lr, feature_cols)."""
    # ── Ensure data exists (generate if missing) ─────────────────────────────
    csv_path = os.path.join(BASE_DIR, "data", "subway.csv")
    if not os.path.exists(csv_path):
        print("[AUTO] subway.csv not found — generating dataset...")
        import subprocess, sys
        subprocess.run(
            [sys.executable, os.path.join(BASE_DIR, "generate_data.py")],
            cwd=BASE_DIR, check=True
        )

    # ── Load and engineer features ───────────────────────────────────────────
    df = pd.read_csv(csv_path)
    df = create_training_features(df)

    # Feature columns
    feature_cols = ['day', 'month', 'year', 'dow', 'is_weekend', 'lag_1', 'lag_7', 'rolling_avg_7']
    feature_cols += [col for col in df.columns if col.startswith('station_')]

    X = df[feature_cols]
    y = df['ridership']

    # ── Train/Test split ─────────────────────────────────────────────────────
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    # ── Train models ─────────────────────────────────────────────────────────
    xgb = XGBRegressor(n_estimators=300, learning_rate=0.05, max_depth=8, random_state=42)
    rf = RandomForestRegressor(n_estimators=100, random_state=42)
    lr = LinearRegression()

    xgb.fit(X_train, y_train)
    rf.fit(X_train, y_train)
    lr.fit(X_train, y_train)

    # ── Evaluation ───────────────────────────────────────────────────────────
    print("=" * 60)
    print("  Model Evaluation Results")
    print("=" * 60)

    metrics = {}
    for name, model, key in [("XGBoost", xgb, "xgboost"), ("Random Forest", rf, "random_forest"), ("Linear Regression", lr, "linear_regression")]:
        preds = model.predict(X_test)
        mae = mean_absolute_error(y_test, preds)
        rmse = mean_squared_error(y_test, preds) ** 0.5
        r2 = r2_score(y_test, preds)
        metrics[key] = {
            "mae": round(float(mae), 2),
            "rmse": round(float(rmse), 2),
            "r2": round(float(r2), 4),
        }
        print(f"\n  {name}:")
        print(f"    MAE:  {mae:,.0f}")
        print(f"    RMSE: {rmse:,.0f}")
        print(f"    R²:   {r2:.4f}")

    # ── Save models ──────────────────────────────────────────────────────────
    models_dir = os.path.join(BASE_DIR, "models")
    os.makedirs(models_dir, exist_ok=True)

    pickle.dump(xgb, open(os.path.join(models_dir, "xgb.pkl"), "wb"))
    pickle.dump(rf, open(os.path.join(models_dir, "rf.pkl"), "wb"))
    pickle.dump(lr, open(os.path.join(models_dir, "lr.pkl"), "wb"))
    pickle.dump(feature_cols, open(os.path.join(models_dir, "feature_cols.pkl"), "wb"))

    # ── Save metrics for dashboard ───────────────────────────────────────────
    with open(os.path.join(models_dir, "metrics.json"), "w") as f:
        json.dump(metrics, f, indent=2)

    print(f"\n{'=' * 60}")
    print("  Models trained and saved successfully")
    print(f"  Metrics saved to models/metrics.json")
    print(f"{'=' * 60}")

    return xgb, rf, lr, feature_cols


# Allow running as a script: python core/train.py
if __name__ == "__main__":
    train_models()
