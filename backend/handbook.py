"""Original synthetic excerpts for a small, fixed systems-viva exercise."""
SOURCES = [
    {"id":"lease", "terms":"lease ttl expiry expires acquire reservation", "short":"A lease has an expiry time; after expiry another client may acquire it.", "detail":"The TTL bounds the lease duration. This does not make a late writer safe."},
    {"id":"release", "terms":"compare token release late cancellation check owner", "short":"Release compares the caller's token with the current owner's token.", "detail":"A late cancellation with an old token cannot remove the newer lease."},
    {"id":"fence", "terms":"fencing fence counter monotonic stale write writes downstream reject rejects", "short":"A fencing counter increases when a new holder acquires a lease.", "detail":"A downstream service must compare the fence and reject stale writes."},
    {"id":"journal", "terms":"journal checksum identify corruption truncated tail restart", "short":"A journal records changes for replay after restart.", "detail":"Checksums detect corruption; a truncated tail is treated differently from a complete bad record."},
    {"id":"page", "terms":"page checksum bytes protect corruption format 4096", "short":"A LeafPage page is 4096 bytes in this exercise.", "detail":"A checksum protects its encoded contents against accidental corruption."},
    {"id":"tree", "terms":"index traverse range tree scan linked leaves", "short":"An index traverses a tree to find the first leaf in a range.", "detail":"A scan can visit linked leaves in order to cover a range."},
    {"id":"wal", "terms":"wal replay committed transaction write ahead log", "short":"A write-ahead log records a transaction before its page writes.", "detail":"Recovery can replay a complete committed log frame to redo page writes."},
    {"id":"rank", "terms":"bm25 rank term frequency phrase bonus change ranking", "short":"BM25 uses term frequency and length normalization in ranking.", "detail":"A phrase bonus can change ranking when exact phrases are present."},
]
