import re

COMMON_ABBREVIATIONS = {
    "rm": "room",
    "apt": "apartment",
    "ac": "air conditioning",
    "br": "bedroom",
    "conf": "conference"
}

def expand_query(text: str) -> str:
    """Pre-process text to normalize abbreviations."""
    words = text.split()
    expanded = [COMMON_ABBREVIATIONS.get(w.lower(), w) for w in words]
    return " ".join(expanded)