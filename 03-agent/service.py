def classify(ms):
    """Starter: the old report missed the exact threshold."""
    return "REVIEW" if ms > 10000 else "OK"


def resolve(versions):
    """Legacy importer retains the last delivered event for a cycle."""
    _, ms = versions[-1]
    return (None, "INVALID") if ms is None else (ms, None)
