import pandas as pd

ALL_STATIONS = ['A', 'B', 'C', 'D', 'E', 'F', 'G', 'H', 'I', 'J']


def create_training_features(df):
    """Create features for batch training — station encoding + lag features."""
    df = df.copy()
    df['date'] = pd.to_datetime(df['date'])

    # Time features
    df['day'] = df['date'].dt.day
    df['month'] = df['date'].dt.month
    df['year'] = df['date'].dt.year
    df['dow'] = df['date'].dt.dayofweek
    df['is_weekend'] = df['dow'].isin([5, 6]).astype(int)

    # One-hot encode station
    station_encoded = pd.get_dummies(df['station'], prefix='station')
    df = pd.concat([df, station_encoded], axis=1)

    # Lag features (per station)
    df = df.sort_values(['station', 'date'])
    df['lag_1'] = df.groupby('station')['ridership'].shift(1)
    df['lag_7'] = df.groupby('station')['ridership'].shift(7)
    df['rolling_avg_7'] = df.groupby('station')['ridership'].transform(
        lambda x: x.rolling(7).mean()
    )

    # Drop NaN rows created by lag
    df = df.dropna()

    return df


def create_prediction_features(date, station, lag_1, lag_7, rolling_avg_7):
    """Create a single-row feature DataFrame for prediction."""
    input_data = {
        'day': [date.day],
        'month': [date.month],
        'year': [date.year],
        'dow': [date.dayofweek],
        'is_weekend': [1 if date.dayofweek >= 5 else 0],
        'lag_1': [lag_1],
        'lag_7': [lag_7],
        'rolling_avg_7': [rolling_avg_7],
    }

    # One-hot encode station
    for s in ALL_STATIONS:
        input_data[f'station_{s}'] = [1 if s == station else 0]

    return pd.DataFrame(input_data)
