# Sprint 9 Backlog & Carry-Overs

Collected during `S9-C.4` (`*sprint retro`, 2026-12-31) from all 8 specialist retros (`Smith`, `Tank`, `Oracle`, `Cypher`, `Morpheus`, `Neo`, `Switch`, `Trin`), `docs/SDLC.md`, `agents/switch/reviews/sprint9.md`, and the owner's 2026-12-30 feature requests.

Nothing below is auto-scheduled; Cypher prioritizes and the owner approves scope before opening Sprint 10.

## 1. Live & Owner Verification (Pending)

| Item | Owner / Suggested | Trace / Source | Notes |
|---|---|---|---|
| Linux native Local TinyASR live check | Owner / Smith | `STORY-SAYSO-35..39`; `S9-C.3` | Download/cancel, 16 kHz mic, IBus commit (no duplicate drafts), 5-min limit with Hold held, long `outputDraft` wrap/scroll at 420px, TUI uncached `Space` |
| Windows `win_amd64` / Python 3.14 install & runtime | Owner | `SDLC.md`; `S9-C.1`/`S9-C.3` | Install `tinyasr==0.3.0` + `av==19.1.0`, explicit download/cancel, CPU dictation, draft display, and `SEC-014` password-box silence |

## 2. Security & Supply-Chain Carry-Overs

| ID / Item | Severity | Suggested Owner | Source / Notes |
|---|---|---|---|
| `SEC-007` lockfile, hash pinning & `pip-audit` target | Low (Open) | Tank / Switch | Unlocked deps (`tinyasr` native wheel increases exposure); add lockfile + `security-scan-python` (`pip-audit`) if owner authorizes |
| `security-scan-sast` & gitleaks hook modernization | Pre-existing gap | Tank / Switch | Add `security-scan-sast` (`bandit --ignore-nosec`); upgrade `.githooks/pre-commit` from legacy `gitleaks protect` to `gitleaks git --pre-commit --staged --redact --ignore-gitleaks-allow`; cover uncommitted working tree in `security-scan-secrets` |
| `SEC-024` `av==19.1.0` eager import / ~112 MB footprint | Low (Open) | Tank / Switch / Neo | `import tinyasr` eagerly loads `tinyasr._audio` + `av` (~29.6 MB wheel / ~106.8 MiB installed FFmpeg/`libx264`/`libx265`) for unused `Model.transcribe()`. Track/request upstream `tinyasr[transcribe]` optional split |
| `SEC-014` Windows UIA password-probe silence | Medium (Open) | Neo / Switch | Extends to `Transcript.draft` on Windows when UIA cannot positively identify a password box |
| `SEC-008` Hold-to-talk open mic & `SEC-011` expiry | Low / High (Accepted) | Switch | `SEC-008` bounded per local session by 5-min limit only; `SEC-011` Linux `fix` acceptance expires **2027-03-09** (warn from 2027-02-23) |

## 3. Code Hygiene & Small Follow-Ups (Post-Sprint-9)

| Item | Suggested Owner | Source | Notes |
|---|---|---|---|
| Hoist `modelStatusText` into `LocalModelState` (`presentation.py`) | Neo / Morpheus | `S9-6.1`, `S9-6.3`, retro | Remove duplicated status formatting across `Main.qml`, `Settings.qml`, and `sayso tui` |
| Add `Dictation.clear_error_if()` | Neo / Morpheus | `S9-6.3`, retro | Avoid `AppPresentation` touching private `dictation._error` directly |
| Cap/scroll `outputDraft` & verify 420px wrapping | Neo / Smith | `S9-C.3`, retro | Guard long continuous drafts without pauses at narrow width / max height |
| Add TUI uncached `Space` pilot test | Trin | `S9-C.3`, retro | Automated pilot press confirming `Space` never auto-downloads or turns mic on |
| Watch Radon C(11–12) & split `AppPresentation._footer` | Neo / Morpheus | `S9-4.1`, `S9-4.3`, retro | Monitor `Dictation._activated`, `state_view`, `finish`; decompose `_footer` if it grows |
| Include `test_import_boundaries.py` + exact filenames in phase selectors | Mouse / Trin | `S9-C.1`, retro | Targeted `-k 'notification_text'` missed `tests/test_notifications.py` (`UAT-S9-P3-09`) and skipped `test_import_boundaries.py` (`local_models.py:174` `os.name`) |

## 4. Docs, Packaging & Tooling Drift

| Item | Suggested Owner | Source | Notes |
|---|---|---|---|
| Update `README.md` top blurb (still Kyutai-only) | Oracle | `S9-C.2`, retro | Update before release so fresh readers see Local TinyASR support |
| Fix 3 broken `#replacing-in-the-box` anchors in `docs/USER_GUIDE.md` | Oracle | retro | Align internal links |
| Add `REQ-LOCAL-ASR-1` to `docs/PRD.md` | Cypher / Oracle | retro | Sync PRD with delivered Sprint 9 capability |
| Bump `[tool.ruff] target-version = "py310"` → `"py312"` | Tank | `SDLC.md`, retro | Align with `requires-python = ">=3.12"` |
| Remove stale `sayso-0.8.0.dist-info` in Linux `venv/` | Tank | `SDLC.md`, retro | Repo venv carries `0.8.0` alongside `0.9.0`; clean-copy setup is clean |
| Declare direct `rich` and `shiboken6` deps in `pyproject.toml` | Neo / Tank | `SDLC.md` | Currently imported directly via transitive deps (`textual`, `PySide6-Essentials`) |
| Align project `bobp` metadata `0.8.1` → `0.9.0` | Bob / Tank | retro | Run `bobp update` when owner authorizes |

## 5. Preserved Prior Board (`docs/sprints/TASK_SPRINT8.md`)

Previous root `task.md` was archived byte-identically to `docs/sprints/TASK_SPRINT8.md`. Unchecked items remain historical/open there until scheduled:
- Windows parity/readiness: `WIN-2` (multi-OS Makefile follow-up), `WIN-3`, `WIN-5`, `WIN-6` (ordinary enablement of expanded replacement awaits separate explicit owner risk acceptance), `WIN-7` (native/network follow-up; STT network issues route to `pi-patch`).
- UI/UX checks: `UX-IMPL-2` (remaining native checks), `TYPO-1` (owner Arimo appearance check), `UX-REVIEW-1`, `WIN-UI-1`, `WIN-UI-2`, `WIN-FIX-1`, `WIN-FIX-2`.
- Prior Sprint 6 closeout (`C.1`–`C.6`) and Sprint 5 carry-overs listed at the bottom of `TASK_SPRINT8.md`.

## 6. Owner Feature Ideas & Optional Enhancements (Out of Sprint 9)

- **Customizable slash codewords** with prompt templates and optional message (owner request, 2026-12-30).
- **Per-text-box dictation history** for cleanup (owner request, 2026-12-30).
- **Multi-language Local TinyASR** (`tinylid` + language picker) and **model cache-clear/disk-usage UI** (if requested).
