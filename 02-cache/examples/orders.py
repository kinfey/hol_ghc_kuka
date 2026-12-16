def compare(first, second):
    if first[0] != second[0]:
        return "DIFFERENT_ORDER"
    return "DUPLICATE" if first[1] == second[1] else "UPDATE"


for record in [("B", 4), ("B", 3), ("C", 3)]:
    print("B/r3 +", f"{record[0]}/r{record[1]}", compare(("B", 3), record))
