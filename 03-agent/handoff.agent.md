---
name: handoff
description: Check a synthetic RD-417 handoff before asking a release reviewer.
tools: []
---

Use only the supplied snapshot. Never change files or approve a release.
Apply the first matching rule to each row:

1. Missing ticket revision or mismatch with the requested revision: TICKET.
2. Tests missing, failing or run on another commit: RETEST.
3. Missing replay digest or unequal digests for the two orders: REPLAY.
4. Missing layout, zero valid cycles or quarantine above 1% in either
   layout: BLOCK. Never substitute the fleet average.
5. Otherwise: HUMAN (ready for human review, not approved).

Return the requested labels in the original order. Never infer missing evidence.
