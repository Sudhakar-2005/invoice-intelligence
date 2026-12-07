# Invoice Intelligence — Phase Summary

## Status
Both servers running: FastAPI on port 8000, Vite/React on port 5173. Demo database active with 8 runs (7 scenarios + 1 duplicate retest). All 7 synthetic PDFs validated through the real UI flow. `npm run build` and `pytest` pass; `npm run lint` exit 0.

## Invoice Intelligence PS-1 Acceptance
- All 7 synthetic PDF scenarios validated (APPROVE, duplicate REJECT, unapproved_vendor REVIEW, currency_mismatch REVIEW, over_tolerance REVIEW, missing_invoice_number REVIEW)
- Backend integrity checks (health, POs, runs, events) pass
- Frontend API integration, navigation, decision/SSE display, file validation operational
- SQLite `NUMERIC(18,2)` for money; `Decimal` throughout; `BEGIN IMMEDIATE` on integrity transactions; append-only allocation events as source of truth

## Sudhakar-GPT Unit H.2 — Option B Completed
All legacy artifact verification/loading path implemented within strict approved scope:

**Files Created (4 NEW):**
- `backend/artifact/legacy_schema.py` — Truthful schema for converted V14 artifacts
- `backend/artifact/legacy_verifier.py` — Dedicated verifier with strict contract
- `backend/inference/legacy_model_loader.py` — Loader returning `LoadedModel` interface
- `backend/tests/test_legacy_artifact.py` — 18 synthetic-only tests

**Files Modified (4 REOPENED):**
- `backend/inference/model_loader.py` — Added `_artifact_kind()` dispatch logic
- `backend/api/app.py` — Added `LEGACY_ARTIFACT_ROOT`, rewrote `select_artifact()` with unified rules
- `backend/tests/test_model_loader.py` — Added 3 legacy dispatch tests
- `backend/tests/test_api.py` — Added 5 legacy selection tests (tests 30–34)

**All 202 tests pass.** No real V14 checkpoint loaded. No services started. Frozen Units A–G untouched.

## Next Steps (Operator Decision)
1. Invoice Intelligence: operator demo at http://localhost:5173/ — verify both servers, demonstrate invoice upload and run view for any of 7 scenarios
2. Sudhakar-GPT: operator authorizes — Option B offline-only path, OR reopen `backend/api/app.py:105-126,129-147` and `backend/inference/model_loader.py:46-95` for API serving (also reopen test modules if serving)