"""
Generate 5-year subway ridership dataset (2021-01-01 to 2026-05-03)
with realistic ridership values above 1,00,000 (1 lakh).
"""
import pandas as pd
import numpy as np
import os

np.random.seed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Date range: 5+ years
dates = pd.date_range(start="2021-01-01", end="2026-05-03", freq="D")

stations = ["A", "B", "C", "D", "E", "F", "G", "H", "I", "J"]

# Base ridership per station (all above 1 lakh)
base_ridership = {
    "A": 285000,   # Majestic — busiest interchange
    "B": 195000,   # MG Road — commercial hub
    "C": 350000,   # KR Puram — heavy commuter traffic
    "D": 162000,   # Baiyappanahalli
    "E": 210000,   # KSR Railway Station — railway link
    "F": 175000,   # Whitefield — IT corridor
    "G": 138000,   # Kengeri — western terminus
    "H": 120000,   # Hosahalli
    "I": 128000,   # Attiguppe
    "J": 115000,   # Jnanabharathi
}

rows = []
for date in dates:
    day_of_week = date.weekday()  # 0=Mon, 6=Sun
    month = date.month
    year = date.year

    # ── Weekday / Weekend factor ──
    if day_of_week < 5:  # Mon-Fri
        weekday_factor = 1.0 + np.random.uniform(-0.03, 0.05)
    elif day_of_week == 5:  # Saturday
        weekday_factor = 0.70 + np.random.uniform(-0.03, 0.03)
    else:  # Sunday
        weekday_factor = 0.60 + np.random.uniform(-0.03, 0.03)

    # ── Seasonal factor (summer peak, winter dip) ──
    if month in [6, 7, 8]:       # Summer peak
        season_factor = 1.12 + np.random.uniform(-0.02, 0.03)
    elif month in [12, 1, 2]:     # Winter dip
        season_factor = 0.88 + np.random.uniform(-0.02, 0.02)
    elif month in [3, 4, 5]:      # Spring ramp-up
        season_factor = 1.02 + np.random.uniform(-0.02, 0.02)
    else:                          # Fall
        season_factor = 1.05 + np.random.uniform(-0.02, 0.02)

    # ── Year-over-year growth (2% per year from 2021) ──
    growth_factor = 1.0 + 0.02 * (year - 2021)

    for station in stations:
        base = base_ridership[station]
        noise = np.random.randint(-8000, 8000)

        ridership = int(base * weekday_factor * season_factor * growth_factor + noise)

        # Ensure always above 1,00,000
        ridership = max(ridership, 100500 + np.random.randint(0, 5000))

        rows.append({"date": date.strftime("%Y-%m-%d"), "station": station, "ridership": ridership})

df = pd.DataFrame(rows)
output_path = os.path.join(BASE_DIR, "data", "subway.csv")
df.to_csv(output_path, index=False)

print(f"[OK] Generated {len(df):,} rows")
print(f"   Date range: {df['date'].min()} -> {df['date'].max()}")
print(f"   Stations: {df['station'].unique().tolist()}")
print(f"   Ridership range: {df['ridership'].min():,} - {df['ridership'].max():,}")
print(f"   Saved to: {output_path}")
