"""Author-selected evidence fragments. Lexical coverage is not semantic accuracy."""
REQUIRED = [
    "after expiry another client", "TTL bounds the lease duration",
    "compares the caller's token", "compares the caller's token",
    "reject stale writes", "reject stale writes",
    "detect corruption", "truncated tail",
    "4096 bytes", "checksum protects",
    "first leaf", "linked leaves",
    "replay a complete committed log frame", "before its page writes",
    "term frequency", "phrase bonus",
]

def coverage(rows, mode):
    if len(rows) < len(REQUIRED) or any(r["expected"] is None for r in rows[:len(REQUIRED)]) or any(r["expected"] is not None for r in rows[len(REQUIRED):]):
        raise ValueError("rubric expects answerable cases first")
    return sum(fragment.lower() in row[mode]["excerpt"].lower()
               for row, fragment in zip(rows, REQUIRED))
