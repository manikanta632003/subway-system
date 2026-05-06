"""
Forecast confidence intervals using ensemble model spread.
Uses the disagreement between XGBoost, Random Forest, and Linear Regression
to estimate prediction uncertainty.
"""
import numpy as np


def get_confidence_interval(predictions: list[float], confidence: float = 0.95) -> dict:
    """
    Compute confidence interval from ensemble predictions.

    Args:
        predictions: List of predictions from different models [xgb, rf, lr]
        confidence: Confidence level (default 0.95)

    Returns:
        dict with keys: mean, lower, upper, margin, spread_pct
    """
    preds = np.array(predictions)
    mean_pred = float(np.mean(preds))
    std_pred = float(np.std(preds))

    # Use model spread as uncertainty proxy
    # Multiply by z-score factor for desired confidence level
    z_map = {0.90: 1.645, 0.95: 1.960, 0.99: 2.576}
    z = z_map.get(confidence, 1.960)

    # Minimum margin of 2% to avoid overconfident estimates
    margin = max(std_pred * z, mean_pred * 0.02)

    return {
        'mean': int(mean_pred),
        'lower': int(mean_pred - margin),
        'upper': int(mean_pred + margin),
        'margin': int(margin),
        'spread_pct': round(100 * (2 * margin) / max(mean_pred, 1), 1),
    }
