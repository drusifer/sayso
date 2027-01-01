# Phase 2: Gates for Core Seam & Model Downloader

**Goal**: Independently verify, security-review, and architecture-review the `phase-1-core-seam` diff before starting `phase-3-tinyasr-runtime`.

## Acceptance criteria

- Trin executes targeted UAT (`docs/sprints/UAT_PLAN_SPRINT9.md`) covering `SEC-021` and `SEC-023` downloader/path/config/audio cases: cross-host redirect, HTTPS→HTTP downgrade, slow-drip wall-clock deadline, oversized `Content-Length`/body, gzip bomb (if decompressed), SHA-256 mismatch, cancel + immediate retry race, `cache_dir("../x")`, symlinked `/home -> /var/home` root, corrupt/unreadable `speech-engine`, legacy `stt.env` isolation, and 16 kHz mic error (`STORY-SAYSO-35` AC4, `STORY-SAYSO-36` AC1–AC7, `STORY-SAYSO-37` AC2/AC4/AC5/AC7).
- Switch completes Step 5a `*sec review` on the `phase-1-core-seam` diff with `bobp make security-scan`, `SAST:` line, and `security gate (phase 1)` verdict.
- Morpheus completes `*lead review` confirming `ADR-0027`/`ADR-0028`, DRY/KISS, and untouched OS edge modules.

## Constraints

- Reviewer is always a distinct persona from Neo; do not re-run unchanged full suites unnecessarily.
- Two failed fix rounds trigger Oracle consultation and user escalation (Anti-Loop).

## Dependencies

- `phase-1-core-seam` (`S9-1.1`, `S9-1.2`) completed.
