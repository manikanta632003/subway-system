STATION_MAP = {
    "A": "Majestic",
    "B": "MG Road",
    "C": "KR Puram",
    "D": "Baiyappanahalli",
    "E": "City Railway Station",
    "F": "Whitefield",
    "G": "Kengeri",
    "H": "Hosahalli",
    "I": "Attiguppe",
    "J": "Jnanabharathi"
}

REVERSE_MAP = {v: k for k, v in STATION_MAP.items()}

# Safe scaling factor to give unique numbers per station WITHOUT retraining model
STATION_MULTIPLIER = {
    "A": 1.2, "B": 1.1, "C": 1.3, "D": 0.9, "E": 1.0,
    "F": 0.8, "G": 0.7, "H": 0.6, "I": 0.65, "J": 0.55
}
