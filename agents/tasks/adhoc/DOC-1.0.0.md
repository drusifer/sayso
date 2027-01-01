- [x] **DOC-1.0.0:** Full source-backed `*ora groom` against shipped SaySo `1.0.0` (`c86181c`), docs-only, uncommitted on `main`.
  (*Owner: Oracle | Level: L2 | Trace: owner docs audit request (2027-01-01); SaySo `v1.0.0` (`c86181c`) | Verification: Every `.py` module in `docs/ARCH.md` tables exists in `sayso/`; zero retired GTK/`paplay` active claims; every local Markdown link & `#heading` anchor across `README.md`, `docs/ARCH.md`, `docs/USER_GUIDE.md`, `docs/DECISIONS.md`, `docs/SDLC.md`, `docs/LESSONS.md`, and `docs/releases/1.0.0.md` resolves; zero bare relative `docs/` links in `README.md`; zero `<!-- RUBRIC-START` outside `agents/templates/`; `git diff --check` exits `0`.*)
  - **Files:** `docs/ARCH.md`, `docs/USER_GUIDE.md`, `README.md`, `docs/LESSONS.md` (and `docs/releases/1.0.0.md` / `docs/DECISIONS.md` / `docs/SDLC.md` only if a concrete factual inaccuracy or broken link is found).
  - **Constraints:** Zero edits to `sayso/`, `tests/`, `pyproject.toml`, `Makefile`, or `.agents/`; zero builds/tests/commits/pushes/tags/installs/launches; preserve `stash@{0}`.
  - **Acceptance criteria:**
    - `docs/ARCH.md`: reconcile EVERY module in both tables against actual `find sayso -name '*.py'` — remove deleted GTK modules (`transcript_view.py`, `level_meter.py`, `diff_view.py`, `compare_pane.py`) and retired claims (`TranscriptView.show_text()`, `vadjustment`, `scroll_mark_onscreen`, `paplay`); add `speech_stream.py`, `speech_engine.py`, `tiny_asr_stream.py`, `local_models.py`, `controller.py`, `hotkey.py`, `notification_text.py`, `comparison_history.py`, `system/paths.py`, `system/notify.py`, `linux/host.py`, `win/host.py`, `win/text_entry.py`, `win/privacy.py`, `win/native.py`, `win/keys.py`; accurately document `SpeechStream`/`SpeechBackend`/`SpeechChoice`, live IBus preedit drafts (`CLEAR`/`COMMIT`, Cleanup ON/OFF, password suppression, `WinTextEntry.update_draft` no-op), `QtMultimedia` sounds (`system/sounds.py` + `cue_queue.py`), and update `## State`, `## Threads`, and `## Data and diagnostics` for both Remote Kyutai (24 kHz) and Local TinyASR (16 kHz, warm model, 5-min limit, private `0o700` cache).
    - `docs/USER_GUIDE.md`: fix all 3 broken `#replacing-in-the-box` links (lines 296, 337, 414) → `#replacing-in-the-box-on-linux`; verify every internal `#heading` anchor and cross-section consistency with `1.0.0` source.
    - `README.md`: reconcile `## Windows (from source, early)` with `docs/USER_GUIDE.md`, `ADR-0025`, and `docs/releases/0.9.0.md` (remove false claim that destructive replacement is disabled while keeping honest pending native acceptance limits); convert all relative `docs/...` links to full `https://github.com/drusifer/sayso/blob/main/docs/...` URLs (PyPI-safe).
    - `docs/LESSONS.md`: append one concise rubric-clean lesson capturing the root cause (sprint-close & pre-release `*ora groom` must audit `docs/ARCH.md` against actual `sayso/` files, programmatically check every Markdown link/`#heading` anchor and PyPI-safe README URLs, run after post-sprint/release doc edits, and never score Grooming Gate `S` while deferring broken links or stale top-level docs).
    - Programmatic verification passes all checks listed in `Verification:` above.

```bobp-handoff
{"version": 2, "loop": "DOC-1.0.0", "kind": "doc", "step": "1 - docs groom",
 "output": "Reconciled ARCH.md, USER_GUIDE.md, README.md, LESSONS.md (docs-only, uncommitted) plus programmatic link/module/rubric/diff-check verification",
 "next": null}
```

## Result
Oracle `*ora groom` PASS (`GROOM: ACCURACY=S USABILITY=S CONSISTENCY=A SYNC=A`), docs-only uncommitted on `main` (`stash@{0}` intact).
`ARCH_MODULES=97 MISSING=[] UNLISTED=[] RETIRED=[]`; `LOCAL_LINKS_OK=40 BROKEN=[]`.
`README_REL_DOCS=[] README_REL_ANY=[]`; `DOCS_RUBRIC_START=[]`; `GIT_DIFF_CHECK=0`.
