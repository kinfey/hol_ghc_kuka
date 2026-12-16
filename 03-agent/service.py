def classify(ms):
    """Starter: the old report missed the exact threshold."""
    return "REVIEW" if ms > 10000 else "OK"
