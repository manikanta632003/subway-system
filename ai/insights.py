def generate_insight(prediction, day, rolling_avg=None, station_name=None):
    """
    Data-driven insight generation using rolling average comparison.
    Produces detailed, percentage-based insights with station context.
    """
    station_label = f"**{station_name}**" if station_name else "This station"

    if rolling_avg and rolling_avg > 0:
        ratio = prediction / rolling_avg
        pct = abs(ratio - 1) * 100
        diff = int(prediction - rolling_avg)

        if ratio > 1.3:
            return (
                f"⚠️ {station_label} is expected to experience a **{pct:.0f}% traffic surge** on {day} "
                f"(+{diff:,} above 7-day avg). Recommend deploying additional trains and crowd management."
            )
        elif ratio < 0.7:
            return (
                f"📉 {station_label} anticipates **{pct:.0f}% lower traffic** on {day} "
                f"({diff:,} below average). Consider reducing service frequency to optimize costs."
            )
        elif ratio > 1.1:
            return (
                f"📈 {station_label} forecasts **{pct:.0f}% above-average** ridership on {day}. "
                f"Extra capacity of ~{diff:,} passengers recommended."
            )
        elif ratio < 0.9:
            return (
                f"📉 {station_label} expects **{pct:.0f}% below-average** traffic on {day}. "
                f"Resource optimization could save operational costs."
            )
        else:
            return (
                f"✅ {station_label} shows **stable demand** on {day} "
                f"(within ±{pct:.0f}% of weekly average). Normal operations sufficient."
            )

    # Fallback to threshold-based
    if prediction > 400000:
        return (
            f"🔴 **Peak demand alert** for {station_label} on {day} — "
            f"{prediction:,} passengers expected. Increase train frequency and deploy crowd control."
        )
    elif prediction > 300000:
        return (
            f"🟡 **Moderate demand** at {station_label} on {day} — "
            f"{prediction:,} passengers expected. Standard high-capacity operations."
        )
    else:
        return (
            f"🟢 **Low traffic** expected at {station_label} on {day} — "
            f"{prediction:,} passengers. Optimize resources for efficiency."
        )
