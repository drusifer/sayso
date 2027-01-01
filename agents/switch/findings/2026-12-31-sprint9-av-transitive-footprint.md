# SEC-024: Unreachable transitive `av==19.1.0` bundles ~112 MB FFmpeg/`libx264`/`libx265` libs

- **Severity:** Low — Unreachable on SaySo's live-streaming path and not redistributed in SaySo's wheel, but adds ~111.9 MB of unpinned native media-codec libraries to every installed user environment (including Remote-only users) and triggers GPL/FFmpeg review if SaySo is ever frozen or bundled.
- **Status:** Open
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `pyproject.toml` (`tinyasr>=0.3,<0.4` → transitive `av>=19.0.2,<20`, installed `av==19.1.0`), `docs/SDLC.md`
- **Class / reference:** CWE-1357 (Reliance on Insufficiently Trustworthy Component / unnecessary attack surface), SLSA 1.2 (minimal dependencies); related to `SEC-007`, `SEC-020`

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Tank | Document `av==19.1.0` FFmpeg/`libx264`/`libx265` redistribution check as a gate before any frozen bundle/installer (already noted in `docs/SDLC.md`); track upstream `tinyasr` optional-extra split if offered | Before any binary bundling / future `tinyasr` bump |
| Switch | ~~Confirm SaySo's streaming path (`tiny_asr_stream.py`) never imports `av` or `tinyasr._audio` in Phase 5a review~~ **Empirically checked in `S9-4.2`:** `sayso.tiny_asr_stream` does **not** import `av` or `tinyasr._audio` at module import time (`False`/`False`), **but `import tinyasr` inside `_open_model()` eagerly imports both `tinyasr._audio` and `av` (`True`/`True`)** into process memory even though `Model.transcribe()` is never called. | Re-check only if `tinyasr` splits optional extra |
| User | Decide whether to keep `tinyasr` as a core dep (accepting ~112 MB `av` in every install, incl. Remote-only users) or ask upstream/switch to an optional extra in a future sprint | Optional product decision (non-blocking) |

## Evidence

- **Reproduce / detect:** `agents/tank/sprint9_phase0.md` §3 (`av-19.1.0-cp312-abi3-manylinux_2_28_x86_64.whl`: `29,627,860` bytes; installed `111,946,281` bytes, 122 files, 35 shared objects in `av.libs/` incl. `libavcodec`, `libavformat`, `libx264-3d1f6fe9.so.165`, `libx265-8033038c.so.217`, `libdav1d`, `libSvtAv1Enc`, `libvpx`, `libwebp`, `libgnutls`).
- **Observed:** `tinyasr==0.3.0` requires `av>=19.0.2,<20` unconditionally; `tinyasr/_audio.py` imports `av` only for `Model.transcribe()`, which SaySo does not call. `sayso-0.9.0-py3-none-any.whl` contains zero `.so`/`.dll`/`av` binaries.
- **Confidence:** High — directly recorded from installed `venv/` and `tinyasr` wheel metadata.

## Impact and Reachability

Not reachable in SaySo's runtime streaming path (`Model.stream()`). Increases disk footprint and latent CVE inventory across all installs while `SEC-007` remains unlocked/unaudited, and would carry FFmpeg/`libx264`/`libx265` licensing obligations if SaySo were ever distributed as a self-contained binary bundle.

## Recommendation

- **Fix:** No immediate code change required. Keep documented in `docs/SDLC.md`, avoid importing `av`/`tinyasr._audio`, monitor `av` advisories once `pip-audit`/lockfile is adopted (`SEC-007`), and consider requesting an optional `tinyasr[transcribe]` extra upstream when updating `tinyasr`.
- **Verify:** Phase 5a check confirming `tiny_asr_stream.py` never imports `av` or calls `Model.transcribe()`.
- **Alternatives rejected:** Vendoring a patched `tinyasr` fork without `av` (maintenance cost disproportionate to an unreachable transitive dep).

## Risk Acceptance

Not accepted (Low informational/hygiene tracking item; no release blocker for `py3-none-any` wheel).
