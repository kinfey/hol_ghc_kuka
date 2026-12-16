# Synthetic package metadata: lockfile -> minimum supported Python version.
requires = {"lock-A": (3, 12), "lock-B": (3, 11)}

for lock in requires:
    for version in [(3, 11), (3, 12)]:
        status = "PASS" if version >= requires[lock] else "INCOMPATIBLE"
        print(f"abc / {lock} / Python {version[0]}.{version[1]}: {status}")
