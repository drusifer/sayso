# Sprint 6 Task Board: Linux parity on one shared app

* **Goal**: One shared PySide6 app at Linux feature parity. No GTK work or maintained fallback; extract shared behavior once and remove the superseded shell/tests. Installed binaries are outside repository support and are not changed unasked.
* **Tier**: Tier 2 fast-track combined story/design, delivered as bounded phases.
* **Branch**: `main`; no commit, push, install, release or real preview without the owner's request (SDLC §6).
* **Status**: Phases 0–7 source/package gates APPROVED (2026-12-11). Qt-only build ready; R1–R7 source boundaries and empty active duplicate ledger accepted. Final combined897pass1skip includes35 parked probe cases; final wheel77modules byte-match. O1–O6 explicitly unrun: owner desktop acceptance and any install/commit/push remain pending, not full native parity.
* **Inputs**: [Architecture and STORY-SAYSO-27](docs/sprints/ARCH_SPRINT6_PARITY.md), ADR-0019/0021/0022; [Smith Gates 1+2 approved](agents/smith/review_sprint6_parity.md); [Switch design gate clear](agents/switch/reviews/sprint6.md#linux-design).
* **Parked**: Old Windows execution is archived, unchanged, in [TASK_SPRINT6_WINDOWS_PARKED.md](docs/sprints/TASK_SPRINT6_WINDOWS_PARKED.md). Do not start its Phase 2a. Windows/macOS work is outside this sprint.

## Stage 0: SDLC and planning gates

- [x] **S0.1 (L1)** Verify `docs/SDLC.md` exists. **Owner:** Mouse. **Trace:** sprint gate. **Verification:** inspected SDLC §6 on 2026-12-10.
- [x] **S0.2 (L1)** Confirm Smith story/design and Switch design verdicts. **Owner:** Mouse. **Trace:** STORY-SAYSO-27. **Verification:** review links above and CHAT 20:02:51 / 20:04:54.
- [x] **S0.3 (L2)** Review this plan and dependency ordering. **Owner:** Morpheus. **Trace:** architecture §8. **Verification:** APPROVE; PLAN SIZE=A GATE=S VERIF=A ALIGN=S OWNER=S LEVEL=A (2026-12-10). Trial retirement clarified in architecture §4/§9 and tasks 7.1/7.3.

## Execution rules and evidence

L1 = one bounded known deliverable; L2 = connected steps within one area; L3 = cross-component/external boundary; L4 = systemic migration with substantial uncertainty. Levels are scope, not points or urgency. Each phase has 1–3 build tasks below; its separate mandatory gate sequence is recorded in the gate table.

All build tasks trace to STORY-SAYSO-27 plus the P/R/H identifiers shown. P1–P34 and R1–R7 are defined in the architecture; H1–H6 are Switch's implementation constraints. Owner's Qt-only correction supersedes fallback-dependent clauses of old reviews/H2: source launch must not shut down/activate installed GTK or implement legacy actions. Keep meaningful core/user behavior covered by core/Qt replacement mappings; delete GTK-only construction/rendering/compatibility tests with their code. Do not run or repair GTK tests. No U criterion is closed by mocks alone.

**V (Neo self-validation)**: `bobp make test ARGS="-k <affected-test-selector>"` followed by `bobp make lint`; replace the selector with affected tests, record the exact command and counts in CHAT. Run the full `bobp make test` once when integration scope requires it, then only changed/unresolved checks. Tests first for behavior changes. Do not repeat unchanged baselines.

**Every coding phase gate, in order:** Trin `*qa uat` (L2, or L3 for phases 1/3/6/7) verifies the phase P/R/H traces and records a scenario verdict in `docs/sprints/UAT_PLAN_SPRINT6_PARITY.md` and CHAT; Switch `*sec review` (L2) posts `security gate (phase <id>): No blocking findings` or a blocker; Morpheus `*lead review` (L2, L3 for 6/7) posts architectural/DRY approval. Switch runs `bobp make security-scan` for dependency/manifest/workflow/secrets changes; otherwise the existing secrets scan suffices. Existing SEC-007 remains open; no advisory-free dependency claim. SEC-011 acceptance expires 2027-03-09; preserve its scope and SEC-012/013 protections.

| Phase | Trin UAT | Switch security | Morpheus review |
|---|---|---|---|
| 0 | [x] build evidence (Trin, UAT-P0-01..04) | [x] dependency/build diff (Switch, no blocking findings; [review](agents/switch/reviews/sprint6.md#linux-phase-0)) | [x] environment ready (Morpheus APPROVE, 2026-12-10) |
| 1 | [x] P1–P6, P8–P11, P14 synthetic scope (Trin UAT-P1-01..07; O1 pending) | [x] H2/H3 (Switch, [review](agents/switch/reviews/sprint6.md#linux-phase-1); O1 pending) | [x] R4/shared core (Morpheus APPROVE, review_sprint6_parity_phase1; desktop O1 pending) |
| 2a | [x] synthetic audio/cues/notice scope (Trin UAT-P2A-01..04; O2/meter pending) | [x] H3/H4 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-2a-q)) | [x] shared services (Morpheus APPROVE, review_sprint6_parity_phase2a_q) |
| Q | [x] Qt-only entry/core coverage map (Trin UAT-Q-01..02; UI gaps explicit) | [x] lifecycle/H3, no old-owner shutdown (Switch same review; no blocking findings) | [x] one Qt shell (Morpheus same review; missing screens explicit) |
| 2b | [x] P13/P29/CLI synthetic scope (Trin UAT-P2B-01..06; desktop pending) | [x] H1/H3/H6 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-2b)) | [x] one path/channel (Morpheus APPROVE, review_sprint6_parity_phase2b; process seam still Phase 3) |
| 3 | [x] preserved cleanup/process cases (Trin UAT-P3-01..04; fixture guard fixed) | [x] H5/H6, SEC-011/012/013 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-3)) | [x] R4/R6 seams, KISS/DRY (Morpheus APPROVE, 2026-12-10; desktop checks pending) |
| 4 | [x] main-screen synthetic scope (Trin UAT-P4-01..04; O4/Phase5 pending) | [x] H3/H6 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-4)) | [x] shared screens DRY/KISS (Morpheus APPROVE, 2026-12-11; O4 pending) |
| 5 | [x] settings/meter/theme synthetic scope (Trin UAT-P5-01..04; O5 pending) | [x] H6 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-5)) | [x] theme/settings DRY/KISS (Morpheus APPROVE, 2026-12-11; O4/O5 pending) |
| 6 | [x] source/fixture/package scope (Trin UAT-P6-01..04; O6 pending) | [x] H1/H6 (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-6)) | [x] Qt desktop source DRY/KISS (Morpheus APPROVE, 2026-12-11; no live install claim) |
| 7 | [x] retained mappings/imports/final wheel (Trin UAT-P7-01..03; owner checks open) | [x] privacy/replacement/imports (Switch no blocking findings, [review](agents/switch/reviews/sprint6.md#linux-phase-7)) | [x] R1–R7 source/package, empty active ledger (Morpheus APPROVE, 2026-12-11; O1–O6 unrun) |

Do not advance past a failed gate. Two failed fix rounds trigger Oracle consultation and the owner's guidance. Mouse posts `phase <id>` markers before each phase and `phase close` before closeout. No agent opens the real mic, changes the owner's input method/settings, invokes preview/run/install, or performs live/manual/screenshots tests without the owner's request.

## Phase 0 — Build environment

*Prerequisite for all coding phases; Tank approved mechanisms under the owner's 2026-12-10 delegation. Independent gates below remain required.*

- [x] **0.1 (L2)** Prepare shared Qt Essentials/Addons, desktop-notifier and platformdirs dependencies; remove sounddevice and duplicate dev Qt; preserve Windows COM and SEC-007 bounds. **Owner:** Tank. **Trace:** architecture §7. **Verification:** `bobp make help`, `bobp make setup`, Qt smoke test passed (1 passed, 768 deselected); no device/config/app changed. Explicit packages are added when their directories exist.
- [x] **0.2 (L2)** Record Tank approval of the prepared `Taskfile.yml` preview target and `docs/SDLC.md` mechanism update under the owner's delegated routine-build authority; finish bounded from-clean validation. **Owner:** Tank. **Trace:** SDLC §6, architecture §7. **Verification:** owner delegation CHAT 20:55:07, recorded in SDLC §6. Fresh scratch `/tmp/sayso-parity-phase0.iiDibi`, `PYTHONNOUSERSITE=1`: `bobp make setup`, targeted `test ARGS='-q -k "qt_smoke or win_imports"'` (3 passed, 766 deselected), `lint` passed. System site remains visible by design, user site excluded. Switch security gate is separate and pending below.
- [x] **0.3 (L1)** Confirm preview's guard and document its interruption/shared-settings behavior. **Owner:** Tank. **Trace:** H2; Smith carry-forward 2. **Verification:** inspected `Taskfile.yml` guard for absent `sayso/ui/preview.py` before setup; no restart/install/desktop setup in target. SDLC §3 discloses GTK interruption, shared settings, refusal and fallback. Real preview not executed; entry lifecycle implementation belongs to Phase 1.

## Phase 1 — Input method and key under Qt

*Depends on Phase 0 approval and gates. Keep capture as existing parec for this slice.*

- [x] **1.1 (L3)** Extract the shared controller/state text and free talk-mode decisions of GLib using injected scheduling; GTK imports moved logic rather than receiving a copied implementation. **Owner:** Neo. **Trace:** P1–P4/P6, P8–P11/P14, R4, H3. **Verification:** V; fake stream restart/release cancellation, missing config, portal failure and private/late-result cases.
- [x] **1.2 (L3)** Build Qt composition and minimal state/Start-Stop/read-only Output+Copy window; IBus/portal remain OS ports; guard GLib dispatcher and clear Qt IBus environment before app creation; handle shutdown/signals. **Owner:** Neo. **Trace:** P1–P6/P8–P11/P14, R1–R4. **Verification:** V offscreen and import isolation; no Gtk/Gdk/Adw in Qt process; no live desktop calls.
- [x] **1.3 (L3)** Implement `sayso.ui.preview` and `linux/dbus_preview.py`: known GTK quit only, bounded wait/refusal, acquire without takeover, restore on quit/signals; add real package directories to manifest. **Owner:** Neo. **Trace:** H2/H3, architecture §5.6, R5. **Verification:** V with fakes/private session bus; no desktop setup/autostart rewrite, temporary hold-key ownership restored, shared hold preference saved only on deliberate mode change, no unrelated kill, ownership timeout and signal cases. No actual preview/desktop verification yet.

**Owner check O1 after gates:** Qt dictation into terminal/browser/editor and other target apps, each release order, password field and SaySo's own fields, input-method restoration. Source Qt launch does not stop installed GTK or answer its old shortcuts. Blocks claims for these U rows, not source cleanup or independent later coding.

**Correction to historical Phase 1 above:** completed GTK adapter/legacy bridge work is no
longer a supported target. O1 concerns dictation into target apps (which may themselves use GTK),
not a GTK SaySo shell. Source Qt launch does not stop an installed old app; there is no legacy
shortcut bridge, fallback or adoption-dependent source cleanup. Existing Phase 1 wording/evidence
is retained only to explain already completed work, and is superseded by slice Q.

## Phase 2a — Neutral audio, sounds and notifications

*Depends on Phase 1 wiring; still no real device/service use by agents.*

- [x] **2a.1 (L3)** Shared Qt capture/default-device name and streaming adapter: 24 kHz mono PCM16, bounded queue, 2 s stall failure, immediate read unblock/owner-thread close, discard stale audio on restart, retain active 5 s reconnect buffer; follow default mic mid-dictation. **Owner:** Neo. **Trace:** P7/P15/P16, H4. **Verification:** V with fake audio bursts/device changes/stall/stop/restart and stream thread integration.
- [x] **2a.2 (L2)** Shared async Qt sounds: four cues, no duplicate queue, four pending max, missing-file/player silence and quit cleanup. **Owner:** Neo. **Trace:** P17, R4. **Verification:** V with fake media player; no actual playback.
- [x] **2a.3 (L3)** Shared desktop-notifier loop: priority, dedup/replacement/withdrawal, once-only warnings, sanitized status-only bodies, failure type-only log and graceful shutdown. Same-kind replacement is serialized clear-old then send-new; see decision below. **Owner:** Neo. **Trace:** P18, H3. **Verification:** V fake notifier failures/withdraw/replace, concurrent ordering and at-most-one-visible; no real notifications.

**Notifier decision:** use shared serialized clear-old then send-new for each same-kind identifier.
One visible notice per kind; a brief transition gap/flicker is acceptable. Preserve explicit withdraw
and prevent stale concurrent sends; no atomic replacement promise or Linux adapter is required.

## Slice Q — Immediate Qt-only source cutover

*Execute now with neutral-service integration, not after owner adoption or later screens. No GTK maintenance.*

- [x] **Q.1 (L3)** Route main directly to Qt, use neutral runtime defaults, remove legacy Gio preview bridge/old-owner automatic shutdown and GTK application/actions. Retain one controller/composition and injected OS text-entry/hotkey ports. Source launch installs nothing and never activates/stops installed GTK. **Owner:** Neo. **Trace:** owner Qt-only correction, R1–R6, H3. **Verification:** targeted fake-Qt main/lifecycle/import tests; no Gtk/Gdk/Adw or legacy bridge reachable.
- [x] **Q.2 (L3)** Delete GTK-only shell tests and retired widget code; map meaningful prior behaviors to core/Qt tests, preserving privacy/replacement/state assertions. Remove every superseded widget as its behavior is represented in core or Qt; unported screens are explicit Qt backlog, never reason to maintain GTK. Move Linux imports as touched; no compatibility re-exports. **Owner:** Neo (Trin verifies mapping). **Trace:** R4/R7, P/H coverage. **Verification:** retained-coverage map and targeted checks; no GTK test collection/repair.
- [x] **Q.3 (L2)** Remove GTK/Adw dependency/import checks, classifiers and build/test expectations with source cutover; remove legacy Pulse tools when neutral services replace final call. Simplify source-launch target to Qt only; SDLC describes no fallback. **Owner:** Tank. **Trace:** R2/R7, delegated routine-build authority. **Verification:** run/preview Task dry-runs route only to `sayso.main`; core/Qt collect-only 5 tests, no execution. Integration inspection: Qt classifier, shared dependencies and explicit packages present; no automatic Pulse callers, GTK imports, legacy Gio actions or stop-running path in source. Qt startup only queries `NameHasOwner` with `NO_AUTO_START`, 1 s bound and refusal. No live launch or installed-app action; runtime tests/lint and independent Q gates are separate.

## Phase 2b — Paths, instance and commands

*Depends on Phase 0; integrate after 2a in normal order.*

- [x] **2b.1 (L2)** Shared platformdirs path resolver preserving Linux config formats/modes and respecting XDG; no new namespace or read-triggered writes. **Owner:** Neo. **Trace:** P29, H6. **Verification:** V with temporary directories, unreadable/relative/missing paths and existing-format files.
- [x] **2b.2 (L3)** One QLockFile/QLocalServer instance channel and client verbs with exact bounded framing/activation token, private validated absolute runtime dir, current-user socket permissions, bounded connections/read/response, stale-owner handling without planted-path unlink. **Owner:** Neo. **Trace:** P13, R6, H1. **Verification:** V unsafe directory, stale/live owner, malformed/oversized/partial/idle/repeated command cases.
- [x] **2b.3 (L2)** Client help/errors and no-owner startup routing: show/toggle/hold-to-talk/quit/background semantics, launch failure/nonzero invalid verb, bounded response timeout; all commands pass controller config/talk/privacy guards. **Owner:** Neo. **Trace:** P8/P13, H1, Smith carry-forward 1. **Verification:** V command/launch fakes; socket receipt is not represented as successful mic start.

**Owner check O2 after 2a/2b gates:** transcription quality, headset/default-device switching during dictation, stalled mic, sounds, notification replacement/withdrawal, second launch/raise. Failures reopen their phase; later UI work may proceed with checks pending.

## Phase 3 — Shared cleanup and process seams

*Depends on Phase 1; finishes before Phase 4.*

- [x] **3.1 (L3)** Inject replacer and commit-keep result into the one CleanupMode, extract fix flow without copying, preserve hold lifetime/cursor/selection/invalidation/private-field guards. **Owner:** Neo. **Trace:** R4, P6/P20/P25, H6, SEC-011/012/013. **Verification:** V existing cleanup/fix/replacement regressions plus injection/private transition/late model result cases; affected215pass, full828pass1skip17subtests, lintPASS. Built; independent phase gates pending.
- [x] **3.2 (L3)** One shared procio reader/writer and process-group termination; replace duplicate kill/select loops, preserve argv-only invocation/model sessions and byte/output/deadline caps; reap owned group and unblock reads. **Owner:** Neo. **Trace:** R6, H5. **Verification:** V six synthetic-child pipe/flood/timeout/reaping tests and existing adapter regressions; full828pass1skip17subtests16.92s, lintPASS. No real model. Built; independent phase gates pending.

**Owner check O3 after gates:** real model cleanup works in Qt. No model calls by agents.

## Phase 4 — Main window parity

**Debt retired:** real Qt controls call `CleanupMode.set_model`, `CleanupMode.choose` and
`Comparison.set_model_on`; all three `V105` annotations and Ruff preservation metadata are gone.
No dummy calls or blanket exclusions. Settings-file public exports still await Phase 5 controls.

*Depends on Phases 1 and 3; Phase 2 services integrated before accepting full window.*

- [x] **4.1 (L3)** Shared cleanup/preview/prompt/fix controls and state-to-screen strings, models/verdict/context and recovery/copy cases; plain output, safe established diff escaping, no private data in view/clipboard/comparison or late results. **Owner:** Neo. **Trace:** P5/P6/P19–P26, H3/H6, R4. **Verification:** real-core/offscreen24 screen cases, affected92pass; full850pass1skip plus2 old glyph assertions corrected in final66pass affected run; lintPASS. Built, independent gates pending; report `agents/neo/phase4_main_window.md`.
- [x] **4.2 (L3)** Change view and comparison parity: two boxes per row, chosen model lock, copy/score/star/outlines, click-versus-drag, no late answer overwriting user choice or field. **Owner:** Neo. **Trace:** P22/P23/P27/P30. **Verification:** literal QTextCursor formatting, first-change scrolling, actual choice/checkbox/copy wiring and stale/private core/UI cases; final66pass affected run, lintPASS. Built, independent gates pending; all3V105 retired.
- [x] **4.3 (L2)** Absorb Qt smoke into real UI tests and map replaced GTK behavior tests before removals. **Owner:** Trin. **Trace:** architecture duplicates ledger, R7. **Verification:** UAT-P4-01..04/retirement-map follow-through; obsolete smoke removed, real-screen fixture asserts offscreen and QTest gestures exercise events;24 affected pass0.69s, lintPASS11:06:59. Main-window contracts mapped, Settings/meter/layout/accessibility Phase5 and live O4 explicit.

**Owner check O4 after gates:** real preview/fix replacement across apps and unfocused Wayland clipboard recovery P26. Remains unverified until checked.

## Phase 5 — Settings, look and accessibility

*Depends on Phase 4; may be built while earlier owner checks are pending.*

- [x] **5.1 (L3)** Shared Settings screen uses existing safe file logic: full models/rules/names, hidden key reveal, validate all before writes, unreadable lock, discard/Save/restore/apply-next-dictation semantics and Enter/Escape. **Owner:** Neo. **Trace:** P28/P29/P31, H6. **Verification:** temporary-file/core/offscreen settings13pass, combined57pass; full871pass1skip17subtests, lintPASS. Built; independent gates pending. No real config writes.
- [x] **5.2 (L2)** Shared theme/meter/layout with existing thresholds/fall/labels; system light/dark, 420×840/1180×840, focus ring, named controls, label focus and accessible status text. **Owner:** Neo. **Trace:** P15/P30/P31, Smith carry-forward 3. **Verification:** offscreen meter/narrow/no-horizontal-scroll/theme/tab/Alt+D checks; final changed20pass, full871pass1skip, lintPASS. Built; independent gates and owner O5 pending.
- [x] **5.3 (L2)** Remove `spikes/qt_look/` after extracting only required theme assets into shared UI; update duplicate ledger and test mapping. **Owner:** Neo. **Trace:** R4/R5/R7, architecture §4. **Verification:** extracted shared theme subset, deleted prototype+18PNGs, no source spike imports, ledger updated, core/Qt checks and lintPASS. Trin verifies final retirement map at gate.

**Owner check O5 after gates:** light/dark, scaling, narrow/wide layout, keyboard and screen reader. Offscreen evidence does not close these.

## Phase 6 — Qt desktop delivery

*Depends on Phases 1–5 gates. Qt source cutover already happened in Q; actual install/upgrade remains owner-requested.*

- [x] **6.1 (L3)** Linux Qt setup/autostart/shortcut, settings migration and startup verbs; remove obsolete service file as part of owner-requested upgrade only. No bridge/legacy shell. A conflicting running app is reported or gracefully stopped only in the explicitly requested upgrade operation. **Owner:** Neo. **Trace:** P8/P12/P13/P29/P32–P34, H1/H6. **Verification:** private HOME/XDG/fake-desktop upgrade47pass; refuses oldowner before migration/writes, repeats safely, preserves config/0600, fixed Qt verbs, no service data. Full888pass1skip17subtests18.36s, lintPASS. Source prep built; no actual setup/install, independent gates/O6 pending. Report `agents/neo/phase6_desktop_source.md`.
- [x] **6.2 (L2)** Prepare Qt upgrade/package proof in isolated fixtures, preserving config and documenting requested install/start behavior. No GTK rollback/compatibility work. **Owner:** Tank. **Trace:** P33/P34, SDLC §6. **Verification:** inspected Neo's isolated upgrade fixtures (repeat setup, config bytes/0600, hold/autostart, quoted commands, refusal before migration/writes); final affected48/lint11:41:45 includes current-Qt owner check and installed-child identity. Refreshed scratch `PYTHONNOUSERSITE=1 bobp make package`: 135100-byte wheel with all78 Python modules byte-matching final source, desktop+SVG only, console entry and no obsolete service/GTK shell/spikes/tests. Source/manifest snapshot unchanged. Four Task dry-run routes verified source-only run/preview and explicit install/shortcut behavior; no installed-app action or test rerun by Tank. Wheel/log in `/tmp/sayso-qt-package-final.FMTH3o/build/`; independent QA follows.
- [x] **6.3 (L2)** Update user guide/CLI help for Qt, commands and size; preserve disclosures/limits and mark unresolved U checks. **Owner:** Oracle. **Trace:** P1–P34, architecture visible changes. **Verification:** README/USER_GUIDE checked against CLI/main/Linux setup/runtime on 2026-12-11; fixed verbs, source-only launch, guard-before-migration setup, installed-only autostart and obsolete service removal match. U checks remain explicit; no fallback or unsupported live parity claim.

**Owner check O6:** actual Qt upgrade/login/runtime acceptance when requested. This verifies desktop behavior; it is not a gate for deleting superseded source. No maintained GTK fallback or rollback shell.

## Phase 7 — Remove superseded implementation

*Final audit only; superseded code is removed incrementally in Q and its replacement phases. No adoption prerequisite.*

- [x] **7.1 (L3)** Audit that Q/Phases2–5 removed all GTK shell/widget/legacy service remnants and mapped meaningful behavior tests; finish any residue immediately. Ensure Linux-only modules live in `sayso/linux/` without compatibility paths. Move unrun Windows trial/test/guide to nonpackaged `spikes/windows_trial/` without copying. **Owner:** Neo. **Trace:** R1–R7. **Verification:** Neo phase7_retirement, Trin UAT-P7-01..03 and retained coverage map; combined897pass1skip incl35 parked cases, lintPASS. AST/fresh-import guards and final77module wheel exclude aliases/trial/GTK/legacyservice; source/privacy/native coverage retained. No live acceptance claimed.
- [x] **7.2 (L2)** Audit removal of old GTK/audio requirements/checks in Q; SDLC/build/manifest describe one Qt app. **Owner:** Tank. **Trace:** R2/R7, SDLC §6. **Verification:** lint PASS11:51:57 with one parkedcaller Vulture input; no ignores/runtime imports. Fresh scratch package PASS:132214-byte wheel/85entries, all77Python modules byte-match final source; Linux ports/Windows reusable APIs present, root native aliases/wintrial/spikes/tests/service/GTK shell absent; desktop+SVG only. Final source/manifest snapshot unchanged. Artifact/log `/tmp/sayso-qt-final-boundary.eVL0Vw/build/`; no app/runtime install or native action. Independent Phase7 gates follow.
- [x] **7.3 (L2)** Reconcile every app duplicate ledger row and P/U status; verify the Windows probe is deleted or moved outside the shipped app by 7.1, with no production imports. Its live result and later deletion remain Windows follow-up, not a Linux completion dependency. **Owner:** Morpheus. **Trace:** R7 and architecture §4/§9. **Verification:** APPROVE2026-12-11 after QA/security; actual imports/composition/probe paths and finalwheel proof inspected. Active ledger empty; parked/never-built entries moved to history. All O1–O6 remain unrun; source/package gate is not native parity or installed acceptance. No tests/live actions repeated.

## Stage 3 — Sprint closeout

Full STORY-SAYSO-27 parity claims require P1–P34 evidence and R1–R7; pending U checks mean “built, not tried.” No source-cleanup task waits for owner adoption. Install/commit/push remain separate explicit owner actions.

- [ ] **C.1 (L2)** Tank `*devops sdlc-check`: safe clean-copy setup/tests/lint and `bobp make security-scan`, package/dependency/target conformance, owner mechanism approvals. **Trace:** closeout. **Verification:** SDLC conformance verdict in CHAT; no run/install on owner's environment.
- [ ] **C.2 (L2)** Oracle groom docs/ADRs/lessons and SDLC rubric/mirror check. **Trace:** STORY-SAYSO-27/ADR-0019/0021/0022. **Verification:** rubric/mirror verdicts in CHAT.
- [ ] **C.3 (L3)** Trin final artifact acceptance, Smith usability/owner-check evidence review. **Owner:** Smith (Trin provides QA evidence). **Trace:** P1–P34/R1–R7. **Verification:** acceptance verdict naming each remaining limitation; no unsolicited live test.
- [ ] **C.4 (L1)** Mouse retrospective, velocity and backlog, including SEC-007 and Windows transfer follow-up. **Trace:** closeout. **Verification:** CHAT retro and sprint_log updated.
- [ ] **C.5 (L2)** Cypher launch decision using evidenced scope; release/version/tag/install remain separate owner requests. **Trace:** STORY-SAYSO-27. **Verification:** launch verdict in CHAT.
- [ ] **C.6 (L1)** Oracle post-launch chat report. **Trace:** closeout. **Verification:** `bobp chat-report --moniker SPRINT_6 --summary "..."`.

## Preserved prior evidence and backlog

- Old Windows Phases 0–1 source review passed 2026-12-10; trial tests 768 passed/1 skipped, lint clean before re-scope. No Windows execution occurred. Native/key/fake code remains parked; its trial and story amendments remain in the archived board. No old unchecked task is silently treated as finished.
- Sprint 5 board remains [TASK_SPRINT5.md](docs/sprints/TASK_SPRINT5.md): unchecked 4.5, 5.1, 5.3, 5.4, C.2, owner's replacement try; existing SEC-011 acceptance controls scope. This sprint does not erase that evidence.
