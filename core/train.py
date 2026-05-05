import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
import pickle
import os

# Resolve path relative to this file so train.py works from any cwd
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

df = pd.read_csv(os.path.join(BASE_DIR, "data", "subway.csv"))
df['date'] = pd.to_datetime(df['date'])

df['day'] = df['date'].dt.day
df['month'] = df['date'].dt.month
df['year'] = df['date'].dt.year
df['dow'] = df['date'].dt.dayofweek

X = df[['day', 'month', 'year', 'dow']]
y = df['ridership']

rf = RandomForestRegressor(n_estimators=100, random_state=42)
lr = LinearRegression()

rf.fit(X, y)
lr.fit(X, y)

models_dir = os.path.join(BASE_DIR, "models")
os.makedirs(models_dir, exist_ok=True)

pickle.dump(rf, open(os.path.join(models_dir, "rf.pkl"), "wb"))
pickle.dump(lr, open(os.path.join(models_dir, "lr.pkl"), "wb"))

print("Models trained successfully")
