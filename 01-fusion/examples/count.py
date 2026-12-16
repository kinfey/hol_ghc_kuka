def parse_count(raw):
    return int(raw)


for raw, expected in [("0", 0), ("12", 12)]:
    before = int(raw) or None
    after = parse_count(raw)
    print(f"{raw!r}: before={before}, after={after}")
    assert type(after) is int and after == expected
