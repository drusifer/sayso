# Phase 0: SDLC Bootstrap & `tinyasr` Supply-Chain Verification

**Goal**: Raise the Python floor to `>=3.12`, install `tinyasr>=0.3,<0.4` via the existing SDLC setup flow, verify wheel contents and upstream model hashes (`SEC-020`), and confirm the package wheel excludes model weights.

## Acceptance criteria

- `pyproject.toml` declares `requires-python = ">=3.12"` and core dependency `"tinyasr>=0.3,<0.4"`, and `docs/SDLC.md` documents the new floor, wheel platforms, `GPL-3.0-or-later` / `Apache-2.0` / `MIT` license compatibility, cache path, and no-Rust/FFmpeg requirement (`STORY-SAYSO-35` AC3, `ADR-0026`).
- `bobp make setup` installs prebuilt `tinyasr==0.3.0` on Linux with zero cargo/rustc/FFmpeg.
- Tank records exact verified `tinyasr==0.3.0` wheel metadata: file list, native binaries, transitive deps, licenses, wheel SHA-256, `Model(...)` `offline=True` (or explicit local-path) API signature, `Partial`/`Commit`/`StreamLimitError` shapes, `.gz` vs decompressed format, and SHA-256 digests/byte sizes cross-checked directly against upstream `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84` (`SEC-020`).
- `bobp make package` produces a wheel with zero model weights or unexpected data files.
- Pre-existing gitleaks/SAST/`pip-audit` hook gaps from Gate 2b are recorded/triaged without expanding Sprint 9 unless authorized by the owner.

## Constraints

- No application code changes (`sayso/*.py`) in Phase 0; manifest, `docs/SDLC.md`, and Tank report only.
- Do not modify `.githooks/pre-commit`, `Makefile` security targets, or lockfile tooling without explicit scope authorization.
- Windows `win_amd64` / Python 3.14 install remains marked pending owner verification.

## Dependencies

- Morpheus Sprint 9 plan review approved before opening Phase 0 execution.
- Prerequisite for `phase-1-core-seam` and `phase-3-tinyasr-runtime` (Neo pins verified hashes/API).
