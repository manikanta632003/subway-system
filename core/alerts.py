def get_level(p):
    if p > 320000:
        return "Critical"
    elif p > 220000:
        return "High"
    elif p > 140000:
        return "Normal"
    else:
        return "Low"
