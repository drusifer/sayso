- [x] **REF-S9-2:** Deliver live intermediate `draft` words into focused text boxes via Linux IBus preedit (`update_draft`) for both Cleanup ON and Cleanup OFF, keeping `WinTextEntry` and non-preedit Linux apps as explicit safe no-ops.
  (*Owner: Morpheus | Level: L3 | Trace: owner live request (2026-12-31); ADR-0029 amendment; STORY-SAYSO-38/39 | Verification: `bobp make test-q ARGS="tests/test_ibus_engine.py tests/test_cleanup_mode.py tests/test_runtime_local.py tests/test_import_boundaries.py"` and `bobp make lint` (10.00/10, Bandit 0), plus security invariant check and Trin QA → Switch Step 5a (mandatory on `ibus_engine.py`, `field_replace.py`, `cleanup_mode.py`) → Morpheus review.*)
  - **Files:** `sayso/linux/ibus_engine.py`, `sayso/linux/field_replace.py`, `sayso/win/text_entry.py`, `sayso/cleanup_mode.py`, `docs/DECISIONS.md` (ADR-0029 amendment), and tests (`tests/test_ibus_engine.py`, `tests/test_cleanup_mode.py`, `tests/test_runtime_local.py`).
  - **Acceptance criteria:**
    - `Passage` adds `preview: bool = True` and `draft: str = ""`.
    - `_finish_raw` always clears `token.draft = ""` and only commits `token.original` when non-empty (never commits draft or empty string).
    - `_native_finished` records `token.landed += token.original + token.draft` only when `token.preedit_active` and `token.original` (COMMIT mode); when `not token.original` (CLEAR mode), nothing landed; always clears `token.draft = ""`.
    - `IBusTextEntry.begin_passage(preview=True)` always creates and binds a `Passage` (even when `preview=False`, so Cleanup OFF streams draft preedit too).
    - `_render_preedit(token)` shows `token.original + token.draft` with `PreeditFocusMode.COMMIT` when `token.original` is non-empty, `PreeditFocusMode.CLEAR` when draft-only, and hides preedit when empty.
    - `commit_passage`: for `not token.preview`, hides/clears draft preedit before calling `_type_words` (keeping `token.valid` intact for subsequent sentences' drafts); for `token.preview`, clears draft, checks overflow/validity, appends `token.original`, and calls `_render_preedit`.
    - `update_draft(token, draft)`: validates active/valid/focused/non-abandoned/non-sensitive (finishing raw on sensitive/focus change), bounds to `MAX_PASSAGE_CHARS - len(token.original)`, dedups identical updates, and calls `_render_preedit`.
    - `discard_passage` clears `token.draft = ""`; `replace_passage` rejects `not token.preview or token.draft`; `FieldReplacer._preview` requires `preview` and empty `draft`.
    - `WinTextEntry.update_draft` is an explicit documented no-op.
    - `CleanupMode` calls optional `update_draft` on `_sync_draft`, `_suppress`, and `finish`.
    - Tests cover Cleanup ON/OFF live preedit, CLEAR vs COMMIT focus mode, privacy suppression & mid-draft sensitive transition, overflow bounding, post-release key abandonment, `fix` compatibility, non-preedit Linux & `WinTextEntry` no-ops, and real `IBusTextEntry` + `CleanupMode` + `TinyAsrStream` integration.
    - **Security invariant:** only `field_replace.py` calls `.forward_key_event(` and zero modules call `.delete_surrounding_text(`.
  - **Gates:** Neo (implemented, 2026-12-31) → Trin (QA PASS, `439 passed, 1 skipped`) → Switch (Step 5a: `No blocking findings`) → Morpheus (active review).

```bobp-handoff
{"version": 2, "loop": "REF-S9-2", "kind": "impl", "step": "4 - review",
 "output": "Implementer: Neo (lint 10.00/10, Bandit 0). Trin QA PASS (439 passed, 1 skipped). Switch Step 5a: No blocking findings. Morpheus code review verdict for IBus live preedit update_draft, WinTextEntry no-op, ADR-0029 amendment, and security invariants",
 "next": null}
```

## Result
Neo implemented (`438 passed, 1 skipped` + `53 passed` post-dedup; lint `10.00/10`, Bandit `0`).
Trin QA PASS (`439 passed, 1 skipped`, lint `10.00/10`, Bandit `0`).
Switch Step 5a PASS (`No blocking findings`, `gitleaks` 421 commits / 0 leaks).
Morpheus APPROVE (`LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`; zero blocking defects).
