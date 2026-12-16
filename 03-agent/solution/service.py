def classify(ms):
    if type(ms) is not int or ms < 0:
        return "UNKNOWN"
    return "REVIEW" if ms >= 10000 else "OK"
