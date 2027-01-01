# Tank State

## Context
- **HEAD / `origin/main`:** `23b0c4c` (`docs: groom 1.0.0 architecture, user guide, README, SDLC, and lessons`), following `c86181c` (tag `v1.0.0`, `release: SaySo 1.0.0`).
- **Working tree at pack time:** Clean (`git status -s` empty). `stash@{0}` intact (`On main: Output text shows only the latest dictation (not committed)`).
- **SaySo `v1.0.0` (`REL-1.0.0`, 2027-01-01) — Tank release evidence:**
  - Commit & immutable tag `v1.0.0`: `c86181ce0ac0c0144f0a6a0cf816f0ec02bc7631` (138 files incl. staged `.agents/` & `agents/templates/`; pre-commit `gitleaks protect --staged --redact`: ~1.15 MB, 0 leaks).
  - Wheel: `build/package/sayso-1.0.0-py3-none-any.whl` (`856362` B, `123` entries, SHA-256 `4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f`); `Version: 1.0.0`, `Requires-Python: >=3.12`, `Development Status :: 5 - Production/Stable`, `License-Expression: GPL-3.0-only`; includes `speech_stream.py`, `local_models.py`, `speech_engine.py`, `tiny_asr_stream.py`, QML/data assets; **0** model weights/binaries/`spikes/`/`tests/`.
  - Pre-commit gates: `bobp make test-q` `1231 passed, 5 skipped, 19 subtests passed in 46.18s`; `bobp make lint` PASS (`ruff` clean, `198` files formatted, `0` Bandit findings, pylint duplicate-code `10.00/10`).
  - `bobp make release`: PASS — `1231 passed, 5 skipped in 47.32s` (`91%` coverage, `8033` stmts / `693` missed), lint `10.00/10`, `gitleaks` `425` commits (`80.69 MB`, `0` leaks), tagged/pushed `v1.0.0`, created GitHub Release `https://github.com/drusifer/sayso/releases/tag/v1.0.0` (`isDraft: false`, `isPrerelease: false`, `2027-01-01T05:31:52Z`).
  - Actions `release.yml`: run `53094939223` was `queued` right after release (`https://github.com/drusifer/sayso/actions/runs/53094939223`); prior `v0.9.0` run `51657842592` was `waiting` on `pypi` approval. Per `agents/CHAT.md` and `23b0c4c`, groomed docs + `docs/SDLC.md` were pushed afterwards (including stale `0.8.0`/`0.9.0` `dist-info` alongside `1.0.0` and completed release/PyPI evidence recorded by Bob; Tank has not re-queried PyPI after `queued`).
- **Sprint 9 supply-chain & SDLC facts retained:**
  - `agents/tank/sprint9_phase0.md` holds full verified `tinyasr==0.3.0` / `av==19.1.0` wheel SHA-256s, `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84` model SHA-256s/byte caps (`en-ru-uk.tzf.gz`, `silero_vad.onnx.gz`; `tinylid` excluded), and `Path`+`offline=True` API evidence.
  - `SEC-024`: `sayso/tiny_asr_stream.py:85` imports `tinyasr` lazily inside `_open_model()`, so `av` (~29.6 MB wheel / ~106.8 MiB installed, FFmpeg/`libx264`/`libx265`) is not loaded at startup, though `import tinyasr` loads `av` eagerly on first Local dictation.
  - Open/deferred items (do NOT claim fixed): Windows `win_amd64` / Python 3.14 install and runtime verification pending owner check; pre-existing `.githooks/pre-commit` legacy `gitleaks protect --staged --redact` (missing `--ignore-gitleaks-allow`), `security-scan-secrets` committed-history-only, missing `security-scan-sast`, missing `pip-audit`/lockfile (`SEC-007`); stale `dist-info` metadata in repo `venv/` only (clean-copy setup has none); `[tool.ruff] target-version = "py310"` lag; `rich`/`shiboken6` transitive direct imports; `bobp` project `0.9.0` vs installed `0.9.1` notice seen on final `REL-1.0.0` chat post.
- **Standing boundaries:** Stay on `main`; do not commit, push, install desktop integration, run `distclean` on active `venv/`, or release without owner authorization; preserve `stash@{0}`.

## Current Task
**Status: Completed / Idle (Sprint 9 + `REL-1.0.0` released; `DOC-1.0.0` groomed & pushed at `23b0c4c`).**
- [x] `S9-0.1`: Python `>=3.12`, `tinyasr>=0.3,<0.4`, `docs/SDLC.md`, `agents/tank/sprint9_phase0.md`.
- [x] `S9-C.1`: `*devops sdlc-check` PASS (caught & verified Neo's fix for `local_models.py:174` platform check).
- [x] Sprint 9 retro posted.
- [x] `REL-1.0.0`: `clean`, `package`, full `test-q`, `lint`, `release: SaySo 1.0.0` commit `c86181c`, `git push origin main`, `bobp make release` (`v1.0.0`), read-only `gh release` / `gh run` checks.
- [x] Packed state before `/clear`.
- [ ] Awaiting next owner-assigned task (none active).

## Next Steps
1. On `/unpack`, check `tail -n 20 agents/CHAT.md` and `git status -s` (expect clean tree on `23b0c4c` with `stash@{0}` intact).
2. Read `docs/SDLC.md` `Last verified:` only if starting a new build/tooling/release task; read `agents/tank/sprint9_phase0.md` only if touching `tinyasr`, `av`, or model hashes.
3. No build, test, or release command is queued. Common next owner-requested items Tank may receive:
   - Harden `SEC-007` / gitleaks (`.githooks/pre-commit` → `gitleaks git --pre-commit --staged --redact --ignore-gitleaks-allow`, `security-scan-secrets`, `security-scan-sast`, `pip-audit`/lockfile) — requires owner authorization.
   - Clean stale `sayso-0.8.0`/`0.9.0` `.dist-info` in repo `venv/` or bump `[tool.ruff] target-version` to `"py312"`.
   - Record owner's Windows `win_amd64` / Python 3.14 verification results in `docs/SDLC.md` once reported.
   - Run `bobp update` only if the user requests syncing `bobp 0.9.0` → `0.9.1`.
4. Do not overwrite immutable tags (`v0.9.0`, `v1.0.0`) or re-run `bobp make release` for `1.0.0`.

---
*Last updated: 2027-01-01*
