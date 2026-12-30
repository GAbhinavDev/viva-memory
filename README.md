# Viva Memory — bounded deletion experiment

## Setup for tests

With Python 3.14 and Node installed, run `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r requirements-api.txt`, then `sh run`. The frozen pins were captured on macOS; they do not include artifact hashes and other platforms have not been verified. The virtual environment is ignored by Git.

This is a deterministic, in-memory teaching prototype with invented data, **not** an LLM, durable memory service or proof of erasure. It uses fixed question ids, structured document kinds and templates. For the return question it selects the latest effective policy and instruction in the fixture (both current as of Dec 30, 2026); it is not a general temporal or language retrieval engine. The supersedes fields document the source relationship. A retrieved distractor contains an irrelevant instruction, but the engine only interprets structured policy/instruction fields. This does not measure a model's prompt-injection resistance.

## Run and inspect

With Node, `sh run` executes the experiment and UI double. `sh run docs/results.js` regenerates the comparison and observed checks; open `docs/index.html` locally to inspect. The page compares the same two questions for A and B under retrieval only, approved memories, and after deleting A:ma. B is a non-deleted control. Citations identify policy-new and instruction-new; ma and mb explain the wording change. The hours question has no supporting document and abstains. `test/check.cjs` contains the specific evidence, preference, false-memory and abstention rubric. Its expected values are hand-authored against the same tiny fixture, not independent relevance judgments or a general benchmark.

## Deletion scope and retained copies

The test primes an approved-memory retrieval cache, summary and session response cache, then deletes A:ma. It checks removal from active records/retrieval, invalidation of those caches, a new summary and export, an existing session and a fresh session. B remains unchanged; account mismatch and unapproved memory are checked. The earlier export and a separate backup deliberately still contain ma. A restore within this same process applies the current tombstone before exposing records. Neither backups nor tombstones are durable here; losing the tombstone or restoring without it could resurrect data. Previously returned responses and copied exports cannot be recalled. The fixture and generated report intentionally retain the synthetic pre-deletion value. No physical media, browser cache, remote service, backup expiration or irreversible erasure was tested.

`ollama` and `llama-cli` were not found on PATH on this machine; no model was installed or used. The displayed results are template-dependent, not model-dependent. To evaluate a real model, the evidence and deletion boundaries, model revision/configuration and independent assessments would need separate tests. Chrome locally displayed account B and the unanswered question on Dec 30, 2026. No remote, CI run or publication is claimed.

## Python ledger experiment
`backend/store.py` is a separate stdlib SQLite experiment; the browser prototype above does not use it. The caller chooses a local database path. It stores account-scoped records, requires an explicit `approved=True` on save, correction and logical restore, and reads sessions, summaries and exports directly from the ledger rather than caching them. Deleted IDs are tombstoned and cannot be reused for that account. A logical restore merges only missing records and consults the current tombstones, rather than overwriting corrections.

`sh run` now also runs Python unittest checks using temporary databases: approval, correction, account-scoped reads, existing and new sessions, export, deletion, normal reopen and tombstone-aware logical restore. It races a save and delete on two connections for 20 iterations; the write lock is acquired before checking the tombstone. This is bounded concurrency evidence, not a proof for every schedule or a crash/power-loss test.

The account ID is a caller-supplied namespace, not authentication. The boolean is a programming gate, not a consent UI. This is not a multi-user service: The in-process FastAPI boundary does not provide authentication, encryption, an integrated model adapter, or a connection to the browser demo. SQLite and filesystem copies may retain old bytes; exports and backups made before deletion remain unchanged. Restoring an old whole database file discards its newer tombstones and can resurrect data. The tested merge only works against the current ledger; it is not secure erasure or a backup retention system.

## Model adapter boundary
`backend/adapter.py` is an unintegrated Ollama-compatible HTTP adapter. `LocalModel` requires a port and model name and refuses to send without `opt_in=True`. Its first hop is fixed to 127.0.0.1, POST /api/generate, with streaming off, temperature 0 and seed 7; it does not follow redirects. The entire supplied prompt goes to that listener. A local service can log or forward data, so loopback is not a guarantee of privacy. The seed is a requested setting, not a promise of identical outputs across models or hardware.

The separate `Fixture` returns labeled canned responses. Failures of the HTTP adapter raise an error rather than silently becoming fixture answers. Tests use synthetic text and a short-lived fake loopback server to check opt-in, request shape, labels, errors and response size. No model was installed or invoked; live inference is unverified. The adapter does not itself retrieve sources, validate citations or defend a model from instructions in documents; it is not connected to the ledger or demo.

## Separate Python retrieval example
A deterministic term-overlap experiment combines the local SQLite ledger with eight synthetic excerpts. It is not wired to the browser or model adapter. See [the rubric, raw results and negative findings](docs/python-evaluation.md); regenerate with `python3 -m backend.evaluation > docs/python-evaluation.json` and run `sh run`. The tests report two expected failures, including a missed abstention and evidence lost to a concise preference. There is no live model evaluation in this experiment.

## Interactive browser retrieval exercise
Open `docs/live.html` locally (or follow the link from the fixed comparison). This is a separate, deterministic browser-only exercise over synthetic notes: term overlap selects a current source, displays the excerpt and provenance, and can attach a fixed Java template when a simulated account has explicitly approved that preference. The superseded policy is excluded. The editable scratch note is displayed as text, including when selected; it is not an instruction and no model sees it.

Preferences are scoped only to simulated A/B and this example, survive the page's simulated new-session button, and disappear on reload; these are not authenticated accounts. Forget clears the selected preference in this tab, not copies, screenshots or prior responses. The page is not connected to the SQLite ledger or loopback adapter. Lexical overlap can return an irrelevant or misleading passage, and the fixed template can omit facts; this is neither semantic answerability nor evidence of prompt-injection resistance in a model. `sh run` includes a DOM-double test for retrieval, account scoping, session, forget and text-only scratch rendering. Chrome was checked locally for retrieval, new-session preference and forget on Dec 30, 2026; no deployment is claimed.


## In-process FastAPI boundary

`backend/api.py` exposes a factory for the synthetic retrieval and SQLite ledger, with answer, list, approved save/correction and delete operations. It is tested through ASGI calls against a temporary database, without a listener. `sh run` checks explicit boolean approval, two account namespaces, correction, deletion, tombstone reuse rejection, retrieval-only mode and one abstention. The earlier two expected retrieval failures remain. The tests do not prove general semantic correctness, erasure, authorization or network safety.

This is not a deployable service: account IDs are caller-supplied strings, not authenticated identities, and the approval flag is not a consent UI. There is no CSRF or origin protection, encryption, server entrypoint, browser integration, import, or model adapter connection. Do not expose it to a network or use real private data. Multiple style IDs resolve by sorted first matching record in the current retrieval implementation; deletion does not erase retained backups, old exports or SQLite remnants. A local model service remains unverified.
