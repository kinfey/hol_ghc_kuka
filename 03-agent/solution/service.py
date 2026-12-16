def classify(ms):
    if type(ms) is not int or ms < 0:
        return "UNKNOWN"
    return "REVIEW" if ms >= 10000 else "OK"


def resolve(versions):
    revision = max(rev for rev, _ in versions)
    winners = {ms for rev, ms in versions if rev == revision}
    if None in winners:
        return None, "INVALID"
    if len(winners) != 1:
        return None, "CONFLICT"
    return winners.pop(), None
