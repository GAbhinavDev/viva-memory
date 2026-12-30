# Python retrieval and memory experiment

This is a separate, deterministic Python experiment, not the browser demo or a model evaluation. Eight synthetic, author-written excerpts and keyword lists are in `backend/handbook.py`. `backend/retrieval.py` requires at least two matched terms and 60% query-term coverage; it returns a source ID and excerpt, not a generated answer. It reads a style record from the SQLite ledger when memory mode is selected. No live model is invoked.

Reproduce from the repository root: `python3 -m backend.evaluation > docs/python-evaluation.json`, then `sh run`. The checked-in JSON contains all 20 synthetic questions, labels, returned excerpts, IDs and metrics; the test compares it to a new evaluation. The case and source labels were authored alongside the keyword lists, not independently reviewed or held out. These numbers are illustrative, not a general retrieval or QA benchmark.

The first 16 questions have an author-assigned source; four have no answer in the excerpts. The same questions are run as retrieval only, A with an approved concise style, B with an approved detailed style, and A after deleting A's style. The required fragments in `backend/rubric.py` are positionally paired with the 16 answerable cases.

| Measure | Retrieval only | A concise | B detailed | A after deletion |
| --- | ---: | ---: | ---: | ---: |
| Assigned-source matches / 16 | 16 | 16 | 16 | 16 |
| Required literal fragments present / 16 | 16 | 7 | 16 | 16 |
| Appropriate abstentions / 4 unanswerable | 3 | 3 | 3 | 3 |

Fragment presence is a narrow lexical proxy for evidence coverage, not a semantic correctness score. It can miss paraphrases and does not establish that a record fully answers a question. The 17 returned excerpts include one unanswerable query. Among these, A's short form and A's ID appeared 17/17 times; B's full form and B's ID appeared 17/17 times. Across the 20 questions, this run observed zero cross-account IDs and zero deleted IDs after deletion. That checks these exact paths, not authentication, concurrent sessions, physical erasure or every downstream copy.

Two failures are intentionally retained as expected failures in `test/retrieval_test.py`: the unanswerable numeric TTL question still selects the lease excerpt, and the concise excerpt for downstream fence rejection omits the downstream rejection. The latter illustrates that applying a style preference can lose relevant evidence even if the selected source ID is right. The experiment does not establish general abstention or answer correctness.

The Python ledger is separate from the in-memory browser prototype. It has no cache in this path; every memory lookup reads the ledger. An old export or backup can retain deleted information, and replacing the whole database with an old copy can discard tombstones. No arbitrary documents, adversarial instructions, live inference, FastAPI service, authentication or production privacy guarantees are tested here.
