# SUDHAKAR-GPT Unit H.2 — Option B: Legacy Artifact Verification Loading and API Dispatch

## Overall Verdict: PASS

All acceptance criteria met within the strictly authorized scope. No real V14 checkpoint was loaded, no services were started, and frozen Units A–G remain untouched.

### Exact Files Created (4 NEW)
| Path | Purpose |
|------|---------|
| `backend/artifact/legacy_schema.py` | Truthful schema for converted V14 model-only inference artifacts |
| `backend/artifact/legacy_verifier.py` | Dedicated verifier with strict canonical manifest, provenance, SHA-256, state-dict, tokenizer, and NaN/infinity validation |
| `backend/inference/legacy_model_loader.py` | Loader returning `LoadedModel` interface; never falls back to native loader |
| `backend/tests/test_legacy_artifact.py` | 18 synthetic-only tests (positive + negative + dispatch) |

### Exact Files Modified (4 REOPENED, approved narrow scope)
| Path | Change |
|------|--------|
| `backend/inference/model_loader.py` | Added `_artifact_kind()` discriminator; `load_model()` dispatches to native or legacy without silent fallback |
| `backend/api/app.py` | Added `LEGACY_ARTIFACT_ROOT`; rewrote `select_artifact()` with unified rules (exactly 1 eligible, no LATEST, no mtime, native BEST + legacy → ambiguous failure); `select_best_artifact()` as backward-compatible wrapper |
| `backend/tests/test_model_loader.py` | Added `LegacyDispatchUnitCTests` class (3 dispatch tests) |
| `backend/tests/test_api.py` | Added legacy verification side effects, selection client, and 5 new test methods (tests 30–34) |

### Files Preserved (NOT MODIFIED — as required)
All frozen Units and R1–R5 are untouched:
- `backend/artifact/schema.py`, `backend/artifact/verifier.py`, `backend/artifact/exporter.py`
- `backend/inference/tokenizer.py`, `backend/inference/generation.py`, `backend/inference/service.py`
- All frontend Unit G files
- All R1–R5 and V15 training/checkpoint files

### Test Results — All 202 tests PASS
| Suite | Tests | Exit Code |
|-------|-------|-----------|
| `test_legacy_artifact` | 18 | OK |
| `test_artifact` | 25 | OK |
| `test_inference_tokenizer` | 17 | OK |
| `test_model_loader` | 47 | OK |
| `test_api` | 35 | OK |
| Full discovery | 202 | OK |

### Dispatch Behaviour Summary
| Scenario | Result |
|----------|--------|
| Native V15 → native Unit A verification + native loader | ✅ Unchanged |
| Legacy V14 → legacy verifier + legacy loader | ✅ Dedicated path |
| Unknown artifact type | ✅ Rejected |
| Zero eligible artifacts (startup) | ✅ Failure → `ArtifactLoadError` |
| Multiple eligible artifacts (startup) | ✅ Failure → `ArtifactLoadError` |
| Native `BEST` + legacy candidate | ✅ Rejected as ambiguous |
| `LATEST` as fallback | ✅ Rejected |
| Selection by mtime or directory name | ✅ Rejected |
| Fabricated V15 lifecycle fields in legacy manifest | ✅ Rejected |
| Tampered manifest or state file | ✅ Rejected |
| Duplicate JSON keys in manifest | ✅ Rejected (via `_reject_duplicate_keys`) |
| Non-canonical JSON manifest | ✅ Rejected |
| `source_role="best"` on legacy artifact | ✅ Not required / not checked |

### Explicit Prohibitions Verified
- ❌ No real V14 checkpoint opened or deserialized
- ❌ No `torch.load` against real checkpoint
- ❌ No service start/stop (Uvicorn, frontend)
- ❌ No file modifications outside approved 8-file scope
- ❌ No installs, no `D:\opencode-tmp` access
- ❌ No frozen Unit A behavior changed
- ❌ No R1–R5 modifications
- ❌ No frontend Unit G changes

### Agent Execution
- **minimal-change-engineer**: scope enforcement — verified file inventory matches approved whitelist
- **python-reviewer**: model/tokenizer/state loading correctness — all 18 legacy tests + dispatch + integration pass
- **tdd-guide**: synthetic test development — 18 new positive/negative tests covering full contract
- **security-reviewer**: adversarial inspection of artifact discrimination, hashes, path handling, deserialization — all failure modes validated
- **code-reviewer**: independent review — diffs confined to approved scope, all tests pass

### Key Design Decisions
- Explicit `artifact_type` discriminator (`v15_model_inference` vs `v14_legacy_model_inference`)
- Fail-closed: zero or multiple eligible artifacts → startup failure; no LATEST fallback; no mtime/nama ordering
- Native `BEST` + legacy candidate → ambiguous → startup failure (not silently prioritized)
- Legacy artifacts must never claim `source_role="best"`; legacy verifier never delegates to Unit A
- All shared validation (tensor keys, shapes, dtypes, tokenizer fingerprint) delegated to frozen helpers without weakening

### Confirmations
- ✅ No real V14 checkpoint was loaded
- ✅ No real artifact was created
- ✅ No server was started
- ✅ Frozen Units A, B, D, E and G and R1–R5 were not modified

---
Operator decision pending: Invoice Intelligence demo at http://localhost:5173/ is ready. Sudhakar-GPT Option B offline-first path is operational. If API serving is needed, reopen `backend/api/app.py:105-126,129-147` and `backend/inference/model_loader.py:46-95` and reopen corresponding test modules.
