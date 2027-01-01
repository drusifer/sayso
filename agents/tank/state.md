# Tank State

## Context
- **REL-1.0.0 pre-commit verification (2027-01-01, `main`, Linux Python 3.15.3):**
  - Owner authorized full SaySo `1.0.0` release: single commit (including staged `.agents/` & `agents/templates/`), `git push origin main`, `bobp make release` (tag `v1.0.0` + GitHub Release triggering `.github/workflows/release.yml`); preserve `stash@{0}`; NO `make install`, NO `make run`, NO `--no-verify`, NO bypassing `pypi` environment approval.
  - `bobp make clean`: PASS (`venv/` preserved).
  - `bobp make package`: PASS — `build/package/sayso-1.0.0-py3-none-any.whl` (`856362` B, `123` entries, SHA-256 `4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f`); `Version: 1.0.0`, `Requires-Python: >=3.12`, `Development Status :: 5 - Production/Stable`; contains `speech_stream.py`, `local_models.py`, `speech_engine.py`, `tiny_asr_stream.py`, QML/data assets; **0** model weights/binaries/`spikes/`/`tests/`.
  - `bobp make test-q`: PASS (`1231 passed, 5 skipped, 19 subtests passed in 46.18s`).
  - `bobp make lint`: PASS (`ruff` clean, `198` files formatted, `0` Bandit findings, pylint duplicate-code `10.00/10`).
  - `docs/SDLC.md` `Last verified` updated to `1.0.0` (incl. `FIX-S9-1`, `FIX-S9-2`, `REF-S9-1`, `REF-S9-2`, Neo's `sayso-0.8.0.dist-info` auto-setup observation, Windows pending, `SEC-007` gaps).
  - `stash@{0}` verified intact (`On main: Output text shows only the latest dictation (not committed)`).
- **Historical context:** Sprint 9 `S9-0.1` (`agents/tank/sprint9_phase0.md`), `S9-C.1` PASS (`2026-12-31`), `0.9.0` tagged `2026-12-24`.

## Current Task
**REL-1.0.0 IN PROGRESS (~60%) — pre-commit gates PASS; proceeding to commit, push, `bobp make release`, and read-only `gh` checks.**
- Build slot (`build/build.out`): held by Tank until `bobp make release` completes.

### Completed
- Pre-flight checks (`pyproject`/`__init__` `1.0.0`, `>=3.12`, `tag v1.0.0` absent, `stash@{0}` intact, `.githooks/pre-commit` executable).
- `bobp make clean`, `bobp make package` (+ wheel inspection), full `bobp make test-q`, `bobp make lint`.
- Updated `docs/SDLC.md` `Last verified` block.

### Next Steps
1. Post pre-commit note to `agents/CHAT.md`.
2. Stage with `git add -A`, verify `git diff --cached --stat` and `git stash list` (no build/temp/secret files).
3. Commit `release: SaySo 1.0.0` (with `.githooks/pre-commit` active — NO `--no-verify`).
4. `git push origin main`.
5. Run `bobp make release` (tag `v1.0.0`, push, `gh release create v1.0.0 --generate-notes`).
6. Read-only `gh release view v1.0.0` and `gh run list --workflow release.yml --limit 3`.
7. Update `agents/tank/state.md`, post handoff to `@Bob` in `agents/CHAT.md`, and return exact SHAs/URLs/metrics to conductor.

---
*Last updated: 2027-01-01*
