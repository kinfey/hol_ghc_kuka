import csv
from io import StringIO


def round_trip(value):
    stream = StringIO()
    csv.writer(stream).writerow([value])
    stream.seek(0)
    return next(csv.reader(stream))[0]


for value in ["00123", int("00123")]:
    result = round_trip(value)
    print(repr(value), "->", repr(result), "PASS" if result == "00123" else "FAIL")
