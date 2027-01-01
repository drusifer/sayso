# SEC-020: Two-party supply-chain trust root and unpinned wheel provenance for `tinyasr>=0.3,<0.4`

- **Severity:** Medium — `tinyasr` is a prebuilt native binary wheel from a third-party wrapper repo running in-process with full user privileges (mic, clipboard, API keys), and copying model hashes solely from its `models.json` creates a single compromised point for both code and weights.
- **Status:** Open
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `docs/sprints/ARCH_SPRINT9.md` §5 & §7, `docs/DECISIONS.md` (`ADR-0026`, `ADR-0028`), future `pyproject.toml` and `sayso/local_models.py`
- **Class / reference:** CWE-494 (Download of Code Without Integrity Check), CWE-1357 (Reliance on Insufficiently Trustworthy Component), SLSA 1.2; related to open `SEC-007`

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Tank | ~~Inspect installed `tinyasr==0.3.0` wheel contents, native binaries, transitive deps, licenses, and `offline=True` behavior; cross-check `models.json` SHA-256 digests and sizes against upstream `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`; record wheel SHA-256; confirm `bobp make package` excludes weights~~ **Done in `S9-0.1` (`agents/tank/sprint9_phase0.md`, verified in `S9-0.2`).** Carry lockfile/`pip-audit` gap under `SEC-007` | Phase 0 complete |
| Neo | ~~Pin the verified upstream-cross-checked SHA-256 digests (`5215d4e6...`, `4f4fd094...`) and compressed/decompressed byte caps (`33400935`/`38257705`, `1936861`/`2204103`) in `sayso/local_models.py`; always pass explicit `Path` objects + `offline=True` to `tinyasr.Model(...)` and single `language="en"` to `model.stream(...)`~~ **Done in `S9-1.2`/`S9-3.1` and verified in `S9-2.2`/`S9-4.2`.** | Code controls complete |
| Switch | ~~Verify pinned hashes, license notes, and `offline=True` enforcement in Phase 5a diff review~~ **Verified in `S9-2.2` and `S9-4.2`; remains Open only for pre-existing `SEC-007` lockfile/hash-pin policy.** | `SEC-007` / future lockfile |

## Evidence

- **Reproduce / detect:** `docs/sprints/ARCH_SPRINT9.md` §5 ("pinned directly from the installed wheel's `models.json` during Tank Phase 0") and §7 ("`tinyasr>=0.3,<0.4`", prebuilt `cp312-abi3` wheel); `pyproject.toml` has no lockfile or hash-pinning (`SEC-007`).
- **Observed:** The Python package (`yshalsager/tinyasr-python`) is maintained separately from upstream models (`dkaraush/tinyasr`). No wheel hash pinning, lockfile, or `pip-audit` target exists in `Makefile`.
- **Confidence:** High (Phase 0 verified) — `S9-0.1` verified wheel SHA-256 (`76ff770b...`), glibc-only `ldd` linkage for `_native.abi3.so`, exact match between `tinyasr/models.json` and `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`, and `offline=True` + explicit `Path` bypass (also directly inspected in `tinyasr/_models.py` during `S9-0.2`). Remains Open until Neo pins the hashes/API contract in code and `SEC-007` lockfile policy is resolved.

## Impact and Reachability

Runtime scope on every fresh install (core dependency). A compromised `0.3.x` wheel release or tampered `models.json` would execute arbitrary native code in the SaySo process with access to microphone audio, clipboard, `stt.env` / legacy `~/.config/pi-patch/stt.env`, and OS text-entry adapters.

## Recommendation

- **Fix:** Cross-check `en-ru-uk.tzf.gz` and `silero_vad.onnx.gz` SHA-256 digests directly against upstream `dkaraush/tinyasr` commit `c2e03f26442ab2e4b9e14c3919a85eede2f86d84` (never rely blindly on the wheel's `models.json`). Consider pinning `tinyasr==0.3.0` (or adopting a hash-pinned lockfile with `pip-audit` under `SEC-007`). Re-verify hashes and `offline=True` on every `tinyasr` upgrade.
- **Verify:** Phase 0 report from Tank confirming wheel file list, transitive deps, license compatibility, upstream-matched SHA-256 digests, and verified zero-network `Model(...)` load; `bobp make package` inspection clean.
- **Alternatives rejected:** Bundling weights in the wheel (out of scope); trusting `tinyasr`'s internal downloader (`ADR-0028`).

## Risk Acceptance

Not accepted. (Addressed as Phase 0 condition; owner would only need to accept if `offline=True` cannot prevent hidden downloads or if lockfile/hash pinning stays deferred past `SEC-007`.)
