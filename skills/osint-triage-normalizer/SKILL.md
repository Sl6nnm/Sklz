---
name: osint-triage-normalizer
description: Extract, normalize, and redact Omani phone numbers (+968), social handles, domains, URLs, emails, and SHA-256 evidence hashes from raw text or files. Use before passing OSINT artifacts to an LLM for entity correlation or confidence grading.
compatibility: Requires Python 3.10+.
---

# OSINT Triage Normalizer

Deterministically extract and standardize OSINT entities locally, compute SHA-256 chain-of-custody hashes, and optionally redact sensitive identifiers before single-shot `:free` model analysis.

## Workflow
1. Run `python3 skills/osint-triage-normalizer/scripts/triage.py --file <path>` (or `--text "<raw>"`, add `--redact` before sending to external `:free` endpoints).
2. Inspect the structured JSON (`evidence_sha256`, `entities`, `entity_count`, `redacted_preview`).
3. Classify findings strictly as **Confirmed** (direct cryptographic/technical match), **Corroborated** (2+ independent signals), or **Unverified** (single claim/mention). Never invent links or attribution not present in the JSON.
