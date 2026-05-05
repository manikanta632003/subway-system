def get_level(p):
    if p > 400000:
        return "Critical"
    elif p > 300000:
        return "High"
    elif p > 200000:
        return "Normal"
    else:
        return "Low"
