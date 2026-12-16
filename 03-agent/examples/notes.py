def release_note(impact, evidence):
    print("User impact:", impact)
    print("Verification:", evidence or "not verified")


release_note("CSV preserves leading zeros", None)
release_note("Search ignores case", "Search for QA matched qa")
