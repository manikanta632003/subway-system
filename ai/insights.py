def generate_insight(p, day):
    if p > 400000:
        return f"Peak demand expected on {day}. Increase frequency."
    elif p > 300000:
        return f"Moderate traffic on {day}. Stable operations."
    else:
        return f"Low traffic on {day}. Optimize resources."
