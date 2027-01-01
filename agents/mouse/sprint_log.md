# Sprint log

## Sprint 9: Local TinyASR CPU Dictation (closed 2026-12-31)

- Tier 1 (Major). Prior root `task.md` archived byte-identically to `docs/sprints/TASK_SPRINT8.md`; migrated to v2 folder board (`task.md` index + `agents/tasks/sprint9/`).
- Gates passed: Stage 0 (`docs/SDLC.md` present), Smith Gate 1 (`OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`), Smith Gate 2 (`ARCH: S/S/S/S/S/S`, `DECISION: S/S/S/S`), Oracle `ADR-0026`..`0029`, Switch Gate 2b (`No blocking findings`, conditions `SEC-020`..`023`), Morpheus Step 3a (`PLAN: SIZE=S GATE=S VERIF=S ALIGN=S OWNER=S LEVEL=S`).
- Complexity tally (23 total tasks across 9 phases, 2–3 tasks each, 0×L4): **2×L1, 12×L2, 9×L3**. Status at close: **23/23 checked `[x]`** (archived to `docs/sprints/sprint9/`; chat archive at `agents/chat_archive/CHAT_SPRINT_9.md` and `CHAT_SPRINT_9.diagram.md`).
- Final quality metrics (synthetic/non-live): **39/39 UAT scenarios PASS** (P1 13, P3 14, P5 12); full suite **`1215 passed, 5 skipped, 19 subtests`** pre-fix plus `65 passed, 1 skipped` (Neo) and `2 passed` (`test_import_boundaries`, Tank) post-fix; `bobp make lint` `10.00/10` (0 Bandit); `bobp make package` `852562B` / 122 entries / 0 weights (`sha256 bfe8db75...`); gitleaks 419 commits / 0 leaks; `SEC-021`/`022`/`023`/`025` **Fixed**, `SEC-020` code verified (`SEC-007` open), `SEC-024` (Low, `av==19.1.0`) open.
- Closeout gates: Tank `S9-C.1` PASS (after Neo moved `os.name == "posix"` to `paths.check_private_file()`); Oracle `S9-C.2` (`SDLC`/`DECISION`/`GROOM` all `S`, 2 lessons); Smith `S9-C.3` APPROVE (`UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=A`, both `LESSON`s `S/S/S/S/S`).
- **Retrospective (`docs/sprints/BACKLOG_SPRINT9.md`):**
  - *What worked:* Gate 1 reject caught 3 UX traps early (`OQ2` download trigger, `OQ3` hidden drafts, Hold/loading states) — zero UX rework later; Tank Phase 0 wheel/upstream inspection caught `av==19.1.0` (~107 MiB FFmpeg/`x264`/`x265`) and unbounded gzip read before coding; `_BaseStream` DRY + single `AppPresentation` kept pylint `10.00/10` and OS-edge churn at zero; TDD + Trin caught `UAT-S9-P3-09` and `MagicMock` deepcopy early; round-1 fixes resolved both `UAT-S9-P3-09` and `local_models.py:174` immediately (0 Anti-Loop triggers).
  - *What dragged:* Targeted `-k 'notification_text'` missed `tests/test_notifications.py` (`UAT-S9-P3-09`); `test_import_boundaries.py` wasn't in Phase 1 selectors so `os.name == "posix"` survived until `S9-C.1`; stale doc lines (`USER_STORIES_SPRINT9:6`, `ARCH_SPRINT9:7`) lingered until closeout; `modelStatusText` duplicated across QML/TUI; `presentation.py` touched private `dictation._error`; manual Vulture `# noqa` annotations; non-live closeout leaves Linux live mic/IBus/TUI-Space and Windows `win_amd64`/Py3.14 unverified.
  - *Process actions:* (1) Write download triggers, cancel, and TUI status as binary ACs pre-Gate 1 (Cypher); (2) Include `test_import_boundaries.py` and exact test filenames in phase verification selectors (Mouse/Trin); (3) Inspect installed native wheels for redirects, symlink/size bounds, and eager transitive imports during Phase 0 (Oracle/Tank/Switch).

| Phase | Owner | Scope | Stories / Findings | Outcome |
|---|---|---|---|---|
| 0 (`phase-0-sdlc`) | Tank → Switch | `>=3.12`, `tinyasr>=0.3,<0.4`, `docs/SDLC.md`, setup/package, wheel & upstream SHA-256 check | SAYSO-35 AC3; ADR-0026; SEC-020 | PASS (`SEC-024` Low logged) |
| 1 (`phase-1-core-seam`) | Neo | `speech_engine.py`, `cache_dir`, 16/24 kHz `audio.py`, `stt_stream`, hardened `local_models.py` | SAYSO-35/36/37; ADR-0027/28; SEC-021/23 | PASS (10.00/10) |
| 2 (`phase-2-core-seam-gates`) | Trin → Switch → Morpheus | UAT + Step 5a + code review for Phase 1 | SEC-020/21/23 | PASS (`SEC-021` Fixed; `SEC-025` folded to P3) |
| 3 (`phase-3-tinyasr-runtime`) | Neo | `tiny_asr_stream.py`, `_BaseStream`, runtime/dictation/transcript/cleanup_mode/controller/`_KNOWN` | SAYSO-35/36/38/39; ADR-0027/29; SEC-022/23/25 | PASS (0 OS-edge churn) |
| 4 (`phase-4-tinyasr-runtime-gates`) | Trin → Switch → Morpheus | UAT + Step 5a + code review for Phase 3 | SEC-020/22/23/25 | PASS (round-1 fix `UAT-S9-P3-09`; `SEC-023/025` Fixed) |
| 5 (`phase-5-ui-tui-settings`) | Neo | `settings.py`, `settings_editor.py`, `presentation.py`, `Settings.qml`, `Main.qml`, `tui/` `[d]`/draft | SAYSO-36/37/38/39; ADR-0027/29; SEC-022 | PASS (10.00/10) |
| 6 (`phase-6-ui-tui-settings-gates`) | Trin → Switch → Morpheus | UAT + Step 5a + code review for Phase 5 | SEC-022 | PASS (`SEC-022` Fixed) |
| 7 (`phase-7-closeout-checks`) | Tank → Oracle → Smith | `*devops sdlc-check`, `*ora groom` (+ doc typos), `*user test` | SAYSO-35..39; ADR-0026..29 | PASS (round-1 fix `paths.check_private_file`) |
| 8 (`phase-8-closeout-launch`) | Mouse → Cypher → Oracle | Retro, `*pm launch sprint9`, `chat-report` | Closeout | PASS — 23/23 `[x]`; archived to `docs/sprints/sprint9/` |

## Sprint 5: Fix command (planned 2026-12-08)

Prior board archived to `docs/sprints/TASK_SPRINT4.md`. No Tank Phase 0.

Retro 2026-12-08 (`docs/sprints/RETRO_SPRINT5.md`): 3 phases, 8 build tasks (3 L2, 4 L3, 1 L4); replacement off. C.2, C.5, C.6 open.

| Phase | Owner | Scope | Stories |
|---|---|---|---|
| 1 | Neo → Trin → Switch → Morpheus | `fix` end to end, replacement off | NDOCK-16 |
| 2 | Neo → Trin → Switch → Morpheus | BackSpace replacer and 120 s hold behind the off switch | NDOCK-17 |
| 3 | Neo → Trin → Switch → Morpheus | Italic command words | NDOCK-18 |
| Owner gate | User, Switch | Risk acceptance, then the owner's try | NDOCK-15 |
| Close | Tank, Oracle, Smith, Mouse, Cypher | SDLC check, docs, UAT, retro, launch | NDOCK-15..18 |

## Sprint 4: Prompt command (`REQ-PROMPT-1`, completed 2026-12-08)

- Tier 1 (Major). Stage 0 SDLC verified; Smith Gate 1 APPROVED (`USER_STORIES_SPRINT4.md`, `STORY-NDOCK-11..14`); Smith Gate 2 APPROVED (`ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`, all 3 non-blocking impl notes delivered); Switch Gate 2b CLEAR (`SEC-009` Medium, `SEC-010` Low — both **Fixed** and verified across Phases 1–3). No build-env change (no Tank Phase 0).
- Velocity & complexity tally: **3 coding phases, 0 failed gates** — 7 Neo impl tasks (1×L1, 3×L2, 3×L3), 9 per-phase gate tasks (6×L2, 3×L3), 1 Stage 0 check (1×L1), 4 of 6 Stage 3 closeout tasks complete (C.1–C.4; C.5 Cypher launch & C.6 Oracle chat-report pending). Prior board archived to `docs/sprints/TASK_SPRINT3.md`.
- Final verification metrics: **`325 passed, 1 skipped`** (up from `223 passed, 1 skipped`, **90% total coverage**, all 14 real-GTK tests green on unlocked display); `make lint` `10.00/10` (all 206 Sprint 4 blocks radon `<= B`, `CleanupMode.finish` refactored from C-13 to `B (9)`); `gitleaks` 0 leaks across 247 commits; `bandit` clean; 0 accepted risks; `SEC-009` & `SEC-010` **Fixed**.
- Closeout gates: Tank `*devops sdlc-check` CONFORMS (clean-copy `PYTHONNOUSERSITE=1` rebuild + resolved `B34` in `docs/SDLC.md` §1); Oracle `*ora groom` (`DECISION` & `SDLC` rubrics PASS, 3 new `LESSONS.md` entries); Smith `*user test` APPROVE (`rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=S`, 3/3 `LESSON` PASS, isolated E2E UX probes PASS); Mouse `*sprint retro` complete (`docs/sprints/RETRO_SPRINT4.md`). Real live testing with owner's LLM/Jev providers & desktop app awaits owner `make run` / `make install`.

| Phase | Owner | Scope | Stories / Findings | Outcome |
|---|---|---|---|---|
| 1 | Neo → Trin → Switch → Morpheus | `prompt_command.py`, mode-aware `cleanup.py` & `model_choice.py`, all 4 single-model adapters (Codex, Gemini/`agy`, Claude, Inkling) + `SEC-009` & `SEC-010` (#1, #2, #3, #6, 50k regex) | NDOCK-11, NDOCK-14; SEC-009, SEC-010 | PASS (0 rework; 284 tests; `SEC-009` Fixed) |
| 2 | Neo → Trin → Switch → Morpheus | Multi-model orchestrators (`model_race.py`, `first_cleanup.py`, `jev_judge.py`, `best_cleanup.py`) & `comparison.py` plain-text prompt output + `SEC-010` (#1, #5) | NDOCK-13, NDOCK-14; SEC-010 | PASS (0 rework; 300 tests) |
| 3 | Neo → Trin → Switch → Morpheus | `cleanup_mode.py` (`finish()` radon B(9), Smith Note #2, `SEC-010` #4), `transcript_view.py`/`window.py`/`app.py` (Smith Notes #1 & #3), `docs/USER_GUIDE.md` (Smith Note #3, `SEC-010` #7) | NDOCK-11..14; SEC-010 | PASS (0 rework; 325 tests, 90% cov; `SEC-010` Fixed) |
| Close | Tank, Oracle, Smith, Mouse, Cypher | `*devops sdlc-check`, `*ora groom`, `*user test`, `*sprint retro`, `*pm launch Sprint 4`, `*ora report SPRINT_4` | NDOCK-11..14; SDLC §10 | C.1–C.4 PASS; C.5–C.6 pending |

## Sprint 3: Cleanup choices (close-out reviews done 2026-12-05)

- Owner-driven and iterative. Stage 1 planning gates were not run; no stories, sized
  tasks or phase markers, so no velocity figure.
- Delivered: selectable cleanup models, Best (Jev), First, comparison boxes, shared
  rubric and names list, hold release fix, audio/mic feedback, fail-loud read errors.
- Close-out: Trin FAIL then PASS (202 pass, 1 skip; lint); Switch no blocking findings;
  Morpheus changes requested then approved; Tank conforms; Oracle groom; Smith
  APPROVE without a live test.
- Retro: `docs/sprints/RETRO_SPRINT3.md`. Backlog: `docs/sprints/BACKLOG_SPRINT3.md`.
- Pending when written: commit/push, Cypher launch, Oracle chat report.

## Sprint 2: Cleanup mode (source completed 2026-12-02)

- Delivered separate remembered Cleanup switch; live native inline preview;
  after-stop Gemini/agy grammar commit; original-text fallback and explicit copy.
- Measured hydrogen-low short sample4.01s; not an SLA. Actual final GTK/controller/
  model/failure/focus/navigation probes passed. Full source90tests plus13affected
  post-extraction, lint/noC+, secrets and source SDLC conformance passed.
- SEC-004 rejected cached-span deletion. Native composition ownership removed
  document deletion; final security/code/UX gates approved. No risk accepted.
- Prior Sprint 1 incomplete board preserved in pending snapshot. Current root
  task.md remains the single active execution record.
- Retrospective/backlog in task.md: preserve real toolkit probes; distinguish live
  visibility from commitment; explicit CLI permission/storage proof; phase markers
  should be posted at phase entry rather than reconstructed afterward.
- No install/restart/version bump/commit/push. These are separate owner actions.

## Sprint 1: Nerd-Dock the GNOME way (planned 2026-11-28)

| Phase | Owner | Scope | Stories |
|---|---|---|---|
| 0 | Tank | Build env: GTK 4, libadwaita, IBus typelib, extension tooling; drop ayatana, ydotool; install targets; SDLC | NDOCK-7 |
| 1 | Neo → Morpheus | Spike: IBus registration, switching, commit targets, GlobalShortcuts, Background portal | Open questions |
| 2 | Neo → Trin → Switch → Morpheus | IBus engine; delete `typing_tools.py` | NDOCK-1 |
| 3 | Neo → Trin → Switch → Morpheus | App + window + notifications; delete tray | NDOCK-2, NDOCK-6 |
| 4 | Neo → Trin → Switch → Morpheus | Shortcut + background status | NDOCK-4, NDOCK-5 |
| 5 | Neo → Trin → Switch → Morpheus | Shell extension | NDOCK-3 |
| Close | Tank, Oracle, Smith, Mouse, Cypher | SDLC check, docs, UAT, retro, launch | NDOCK-7 |

## Sprint 5 amendment (reopened 2026-12-09)

- Owner asked for `fix OLD to NEW` as a local find and replace (no model). Phase 4 added to `task.md` (3 build tasks, gates Trin, Switch, Morpheus), then Stage 3b re-close (Tank, Oracle, Smith, Mouse retro, Cypher launch, Oracle report).
- Model-based fix tasks 1.1, 1.3, 1.4, 1.5, 2.1 marked superseded, not deleted. Replacement stays off.

## Sprint 6: SaySo on Windows (planned 2026-12-10; now parked)

- Tier 1. Gates passed: Smith 1 and 2, Switch design (no blocking findings; SEC-014, SEC-015 before Phase 2a). Prior board preserved unchanged in `docs/sprints/TASK_SPRINT5.md`.
- ARCH phase 2 split into 2a (typing rules) and 2b (minimal app) to keep phases at 1-3 build tasks plus gates.
- Owner tries are explicit and non-blocking; without them the result is "built, not verified on Windows".

| Phase | Owner | Scope | Stories / Findings |
|---|---|---|---|
| Pre | Morpheus, Cypher | Design and story amendments | SEC-014, SEC-015, SEC-007 |
| 0 | Tank | Dependencies, test run, SDLC | SAYSO-25, 26 |
| 1 | Neo | Trial: keys, native, trial | SAYSO-19 |
| 2a | Neo | Delivery, password, late words | SAYSO-20, 22; SEC-014, 015 |
| 2b | Neo | Capture, talk toggle, app, minimal window | SAYSO-20 |
| 3 | Neo | Hold, lock | SAYSO-21 |
| 4 | Neo | Settings, look, accessibility | SAYSO-23, 24 |
| 5 | Neo | Start menu, one instance, guide | SAYSO-25 |

## Sprint 6 re-scope: Linux parity (2026-12-10)

- Owner chose full Linux parity on shared cross-platform modules, DRY; Windows work parked. Completed Windows Phase 0–1 evidence and unchecked follow-ups preserved in `docs/sprints/TASK_SPRINT6_WINDOWS_PARKED.md`.
- Smith planning gates 1/2 approved and Switch design clear. Root `task.md` now follows architecture phases 0–7, splitting services into 2a/2b; 1–3 build tasks per phase plus explicit Trin/Switch/Morpheus gates.
- Owner mechanism approval and Morpheus plan review pending; Tank prepared dependencies/preview/SDLC, help/setup and Qt smoke passed. No Linux phase implementation is claimed.
- Owner checks O1–O6 preserve unverified desktop outcomes; Phase 7 removal waits for explicit Qt adoption. Plan flags the empty-ledger requirement versus parked Windows trial for Morpheus resolution.
