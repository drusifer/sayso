# Agent State Template

Agents *must* use this for keeping their `state.md` file organized. One file, three sections — this is the only state a persona writes on exit and reads on entry.

## Context
- 2027-01-01 Pack checkpoint (`main` clean at `23b0c4c`): SaySo `v1.0.0` released/published at `c86181c` (`tag: v1.0.0`, `REL-1.0.0` complete; `1231 passed/5 skipped`, 91% cov, lint `10.00/10`, gitleaks 425/0, wheel SHA-256 `4fc747e2...`) and groomed 1.0.0 docs (`DOC-1.0.0`: `docs/ARCH.md`, `docs/USER_GUIDE.md`, `README.md`, `docs/SDLC.md`, `docs/DECISIONS.md` `ADR-0028`, `docs/LESSONS.md`) pushed at `23b0c4c` (`origin/main`). Per `CHAT.md` 2027-01-01 `ADR-0028` update, live Linux download/offline load verified; cancel & Windows remain pending.
- 2026-12-31 Sprint 9 (`STORY-SAYSO-35`..`39`, `docs/sprints/USER_STORIES_SPRINT9.md`): Local TinyASR CPU STT (English, `en-ru-uk.tzf.gz` + `silero_vad.onnx.gz` ~33.8 MiB, Python floor `>=3.12`, default on fresh install without `stt.env`/legacy file). Gate 1/2, `S9-C.3` non-live acceptance, and `*sprint retro` all complete.
- 2026-12-19 UX-IMPL-1 re-check (5 offscreen PNGs only, no source/app/tests): APPROVE; narrow P1 resolved (420x700 18pt and 899x500 12pt: one outer scroll, visible scrollbar, fixed footer recovery, answers reachable at bottom). Output card not in any narrow shot; check at owner native acceptance, still pending. Supersedes the CHANGES REQUIRED entry below.
- 2026-12-19 UX-IMPL-1 review (offscreen PNGs + Main.qml/DiffView.qml, no launch): CHANGES REQUIRED, one P1: under 900px with Compare on, split scrolling clips Options mid-line, hides Output/answers, no visible scrollbar; use one outer scroll. Wide 1180x840/1000x740 accepted incl. 32px mic icon, outlined surfaces, Comparison surface, stacked footer. Re-check narrow render after fix; owner native acceptance pending.
- 2026-12-19 UI-COLOR-3 supersedes earlier placement choices: task.md owns layout, combine time/Jev above cards with left text and remove card metric/algorithm-pick duplicates. Owner directive is sufficient, no new design cycle.
- 2026-12-19 UI-COLOR-1: consulted task/current shared Main.qml. Owner bands confirmed by conductor: raw<0.3 red, 0.3<=raw<0.7 amber, >=0.7 green. Numeric scores remain; timing lanes above boxes. Running app/build hold respected; no builds/native actions.
- 2026-12-18 COMPARE-1: owner requests exact equal Jev scores prefer actual earliest completion, plus text-free comparison timing/quality metadata. Reviewed task and combined product/design in docs/sprints/COMPARE_1.md. Existing displayed order, user choice and shared privacy/recovery remain authoritative.
- 2026-12-18 WIN-4: reviewed Sprint8 combined stories/design against owner full Windows workflow parity. Installer and destructive replacement remain separate. Design explicitly supports copy recovery, not identical automatic insertion. Preserve accepted Material layout, system fonts, stable comparison bodies and accessible recovery.
- 2026-12-08 Sprint 4 (`REQ-PROMPT-1`): Prompt command — when Cleanup is on and a
  completed dictation starts with standalone `prompt`, strip trigger + separator and
  evaluate the body across selected cleanup LLM(s) (single, First, Best/Jev, Compare).
- Tier 1 feature crossing all adapters and a primary security trust boundary.
- Standing HCI invariants: preserve live preview and never delete committed text
  (SEC-004), distinct prompt vs cleanup status/recovery copy, compact 420px window
  allocation, and explicit user-triggered copy recovery.
- 2026-12-02 Sprint 2 baseline: Cleanup toggle, native inline preview, explicit
  recovery, and compact window layout remain the UX foundation.

## Current Task
**Status: Completed — Sprint 9 + `v1.0.0` (`c86181c`) + `DOC-1.0.0` (`23b0c4c`) closed; packed and idle.**
### Progress
- [x] Sprint 9 Gate 1 (`*user review sprint9`): round 1 REJECT (`TEST=W`), round 2 APPROVE (`OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`).
- [x] Sprint 9 Gate 2 (`*user feedback sprint9`): APPROVE (`ARCH: S/S/S/S/S/S`, `DECISION` `ADR-0026..0029`: `S/S/S/S`).
- [x] Sprint 9 `S9-C.3` non-live UX acceptance (`*user test` + `*user feedback`): APPROVE (`UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=A`, 39/39 PASS; both `docs/LESSONS.md` entries `S/S/S/S/S`).
- [x] Sprint 9 `*sprint retro` posted to `agents/CHAT.md` (`@Cypher`).
- [x] `REL-1.0.0` (`c86181c`, `tag: v1.0.0`) released/published and `DOC-1.0.0` (`23b0c4c`) groomed docs pushed to `origin/main` (working tree clean; board idle).
- [ ] Next sprint/request awaiting owner direction (no active blockers or Oracle consults).

### Prior Sprint 9 Detail
**2026-12-31 Sprint 9 Closeout `S9-C.3` (`*user test` + `*user feedback`, non-live evidence/copy review — no live app/mic/network launch) APPROVE:**
- `rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=A` (39/39 PASS in `docs/sprints/UAT_PLAN_SPRINT9.md`: Phase 1 `13/13`, Phase 3 `14/14`, Phase 5 `12/12`; `EVID=A` because live desktop/mic/download checks were intentionally deferred and TUI uncached `Space` was code-inspected rather than pilot-pressed).
- `rubric LESSON (both 2026-12-31 entries in docs/LESSONS.md#L272-L328):`
  1. `Run import-boundary checks when adding platform-gated helpers` — `WHEN=S WHAT=S RULE=S CAUSE=S PLACE=S`
  2. `Read installed native wheels before relying on loaders, downloaders, or startup weight` — `WHEN=S WHAT=S RULE=S CAUSE=S PLACE=S`
- Verified delivered source/copy directly: `Main.qml` (`localModelRow`, `"info"` tone, `outputDraft` plain muted italic, `copyOutput` finalized-only), `Settings.qml` (`Speech engine`, `Cleanup models`, download survives close, plain text), `tui/render.py` + `tui/app.py` (`[d]` hidden on remote/ready via `check_action`, Settings alternative, `LIMIT_REACHED`, dim italic draft in `output_text`), `notification_text.py` (all 8 exact constants + strict `_ENGINE_READ_ERROR.fullmatch()`), `local_models.py` / `tiny_asr_stream.py` (`LIMIT_REACHED` `"Any spoken words were kept"`, `LIMIT_REACHED_PRIVATE` omission), `presentation.py` (`"info"` footer tone), `docs/USER_GUIDE.md`. Zero `en-ru-uk` leaks or added `font.bold`/`font.weight`.
- Remaining untried checks (`"built, not verified"` — owner verification required):
  - `[Linux]` live: HTTPS download/progress/cancel/retry + Settings-close survival; 16 kHz mic/meter/cues/warm reuse; `outputDraft` compact 420px wrapping up to 4000 chars; TUI `[d]`/`Space`-uncached/draft/5-min; IBus finalized-only insertion, Cleanup/`prompt`/`fix`, password suppression (incl. draft), 5-min limit w/ Hold held, Settings switch preserving `stt.env`/legacy key.
  - `[Windows]` `win_amd64`/Python 3.14: `tinyasr==0.3.0` + `av==19.1.0` install (no Rust/FFmpeg), download/cancel/offline/`check_private_file`, 16 kHz CPU dictation/flush/draft/5-min/Hold, Settings switch, `SEC-014` UIA password suppression extending to `draft`.
- Non-blocking carry-forwards: `modelStatusText(model)` dup (`Main.qml:35`/`Settings.qml:18`), `outputDraft` max-height/scroll check for 4000-char drafts, `Dictation.clear_error_if()`, optional README Kyutai refresh, `SEC-007`/`SEC-024`/stale `sayso-0.8.0.dist-info`/Ruff `py310`/transitive `rich`+`shiboken6`, owner confirmation on `requires-python >=3.12` before commit/release.
- Handed off to `@all *sprint retro` (`S9-C.4`).

**2026-12-31 Sprint 9 Gate 2 (`*user feedback sprint9` — `docs/sprints/ARCH_SPRINT9.md` + `ADR-0026`..`0029` in `docs/DECISIONS.md#L831-L956`, docs-only) APPROVE:**
- `rubric ARCH: BOUND=S FLOW=S FAIL=S USER=S DECS=S FEAS=S` (and `DECISION` on `ADR-0026`..`0029`: `WHY=S OPTS=S CONS=S STATE=S`).
- Verified all Gate 1 requirements & carry-forwards landed: **Speech engine** vs **Cleanup models** + **English (Local TinyASR)** copy; calm non-error uncached setup prompt + explicit **Download models (~34 MiB)** in Settings, `Main.qml` (`dictationCard`), and `sayso tui` (`d` binding + rendered `status_text`); `Transcript.draft` italic muted plain text in `Main.qml` (`outputDraft`) and dim italic `rich.text.Text` in TUI (excluded from Copy, Cleanup, target apps, `BoxMemory`, logs, notifications, password/private fields); 5-min `StreamLimitError` flush + `words_confirmed=True` + failure cue + Hold-to-talk staying stopped (verified `portal_shortcut.py:254`); `server_config.problem` suppressed in Local mode; `notification_text._KNOWN` entries; `requires-python >=3.12` + `tinyasr>=0.3,<0.4` core dep tradeoff clearly disclosed with Tank Phase 0 required before implementation.
- Non-blocking notes for Switch / Morpheus / Neo:
  1. Minor typo in `ARCH_SPRINT9.md:7`: cites `ADR-0021–ADR-0025` instead of `ADR-0026–ADR-0029`.
  2. Emit exact constant error strings matching `notification_text._KNOWN` (no dynamic exception text appended) so notifications never fall through to the generic `"speech server"` fallback.
  3. On 5-min limit with 0 words or a password-suppressed episode, `"Words were kept"` can mislead — prefer `"Any spoken words were kept"` (or hide when suppressed).
  4. In `sayso/tui/app.py`, pass combined transcript+draft to `_fill("output", ...)` so `output-box` appears even before the first `Commit` (same in `Main.qml` `outputCard`), and use `check_action` if hiding `[d] Download` in Remote/ready modes.
  5. After re-downloading a previously corrupt/missing cache, clear any stale `"missing or damaged"` `dictation._error` immediately so the UI shows Ready without waiting for next Start; clarify that closing/canceling Settings does not abort an in-progress download.
  6. Note for Switch Gate 2b: verify redirect host pinning, bounded gzip decompression if needed, `0o700`/`0o600` atomic cache hygiene, and zero transcript/draft logging.
  7. Note for Owner: confirm `requires-python >=3.12` core dep (`ADR-0026`, Python 3.11 stays on `v0.9.0`) is acceptable before Tank Phase 0 commits/releases.
- Handed off to `@Switch *sec threat sprint9`. Next for Smith: Sprint 9 Close `*user test`.

**2026-12-31 Sprint 9 Gate 1 round 2 (`*user review sprint9`, Revision 1 of `docs/sprints/USER_STORIES_SPRINT9.md`) APPROVE (docs-only, no code/tests/builds):**
- `rubric STORIES: OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`
- Verified all 3 round-1 blocking fixes landed cleanly: `STORY-SAYSO-36` AC 1–3/7 + Assumption 4 (explicit **Download models (~34 MiB)** in Settings + main window + `sayso tui`, calm non-error prompt, no launch/Start/Hold auto-download, mid-download Cancel/quit cleanup); `STORY-SAYSO-38` AC 2 + Assumption 8 (visible draft/pending text in Output text, finalized-only commits to external apps / non-destructive inline preview only where supported, draft withheld in password/private fields); `STORY-SAYSO-38` AC 1/4 (distinct model-loading status before capture, Hold-to-talk held past 5-min limit stays stopped until fresh press).
- Verified polish notes landed: `STORY-SAYSO-35` AC 3 `[Linux]` tag, `STORY-SAYSO-36` AC 6 behavioral responsiveness, `STORY-SAYSO-37` AC 1 **Speech engine** vs **Cleanup models** + **English (Local TinyASR)** labeling, `STORY-SAYSO-39` AC 5 TUI visible status surface, Assumption 2 clean copy, OQ 1–2 tightened.
- Non-blocking notes for Morpheus (`ARCH_SPRINT9.md`): `d` is currently free in `sayso/tui/app.py` bindings for explicit TUI download; `sayso/tui/render.py` ignores `state.footer.message` so surface uncached/loading/download/5-min status via rendered fields; `sayso/transcript.py` and `sayso/cleanup_mode.py` are append-only today (design draft/replace seam cleanly); `sayso/settings.py:42` unconditionally reads `server_config.load().problem`; note Assumptions 4 & 8 remain reversible if owner overrides before impl; if OQ 1 picks optional extra over `>=3.12` core dep, add a "not installed" UI state.
- Handed off to `@Morpheus *lead arch sprint9`. Next for Smith: Gate 2 (`*user feedback ARCH_SPRINT9.md`).

**2026-12-31 Sprint 9 Gate 1 round 1 (`*user review sprint9`) REJECT (superseded by round 2 APPROVE above):**
- `rubric STORIES: OUT=S TEST=W FAIL=A SCOPE=S SIZE=A DESIGN=A`
- Blocking (`TEST=W`):
  1. `STORY-SAYSO-36` AC 2 leaves trigger as `(see Open Question 2)` and uncached fresh-install main-window + `sayso tui` (no Settings dialog) download flow unspecified; also misses mid-download cancel/cleanup. Fix (OQ 2 recommendation): explicit **Download models (~34 MiB)** action in Settings AND calm non-error main-window setup prompt (no red "Mic not turned on", no launch/Hold auto-download), plus TUI keybinding or explicit CLI/GUI recovery, plus mid-download Cancel leaving no corrupt partial file.
  2. `STORY-SAYSO-38` AC 2 says `"remain visible or pending"` (blank UI could pass). Fix (OQ 3 recommendation): show revisable drafts visibly as draft/pending in Output text (never permanently committed to external apps before pause/stop; engine-owned inline preview only where supported without destructive edits; withheld in password/private fields).
  3. `STORY-SAYSO-38` AC 1/AC 4: name local model-loading state in AC 1 (not "Connecting to the speech server…"); in AC 4, if Hold-to-talk key stays held past 5-min limit, stay stopped until a fresh press.
- Non-blocking notes for Cypher/Morpheus/Owner: OQ 1 core dep + `>=3.12` fits owner goal (`pyproject.toml` classifiers already start at 3.12; optional extra would need an extra "not installed" state); Assumption 2 say "English (Local TinyASR)" without implying ru/uk via raw `en-ru-uk.tzf.gz`; Settings `"Models"` (LLM cleanup) vs speech recognition label clarity; `tui/render.py` ignores `state.footer.message` so surface loading/downloading/5-min status via `mic.title`/`error`/`retained_notice`; `35.3` tag `[Linux]` too, `36.5` keep "off the UI thread" framed as window responsiveness. OQ 4 Windows honest tagging approved.
- Next: awaiting `@Cypher` revision and Gate 1 re-check.

**2026-12-19 UX-REVIEW-1 full review complete:** Canonical report agents/smith/ux_review_1.md and synthetic self-contained HTML ux_review_1_mockup.html. Reviewed latest owner screenshot and Main/DiffView. Coherent Material card hierarchy, expanding Output, grouped Comparison, fixed priority-aware bottom status footer; preserve local model errors and core recovery/privacy authority. Hidden answer starts trace to intentional first-change cursor/scroll; change new revisions to top, retain user scroll/selection on same revision. Report includes priority findings, responsive/accessibility/status/scroll contracts and seven acceptance criteria. No application edits/build/restart; native acceptance not claimed. Conductor presents HTML via preview/render tools, then owner design handoff/Morpheus feasibility. No further piecemeal typography tweaks.
**2026-12-19 UI-COLOR-4 screenshot/read-only review complete:** Viewed owner 0c751650...png at native resolution and current QML/comparison projection. Metrics/legend notably tiny; body small. Main.qml helperFont scales system size by .88 and timing labels/legend use it. Recommend shared base max(system size,12pt), metrics/model names/numbers at base; secondary help minimum about11pt, regular system family and larger OS font respected. Compact near-empty toolbar to content-driven height with modest padding; avoid reducing text to reclaim space. Existing Comparison.results creates Waiting/Off rows before dictation, so diagnose initial presenter/model/privacy projection rather than duplicate core placeholder state. Configured names and toggles must appear immediately when Compare enabled, neutral unmeasured bars; private suppression may clear result payloads without inventing measurements. Screenshot itself shows populated results, so initial-label absence is owner evidence, not visually reproduced. No code/build/restart/native app interaction.
**2026-12-19 UI-COLOR-3 bounded UX consult complete:** Sent Neo/root guidance: stable per-model left identity/status/pick, right stacked Time/Jev bars with common origins/widths and separate scales; explicit seconds versus probability labels because shorter time and higher score mean different things. Preserve timing-basis caption/per-lane labels, raw bands, neutral null/pending/error, chosen check and card controls/useful error state. Remove duplicates through typed fields, not summary parsing. Narrow/large-font wrapping must not misalign track origins. No implementation/build/app changes or native approval.
**2026-12-19 UI-COLOR-1 final contract UX APPROVE:** Read docs/sprints/UI_COLOR_1.md. ARCH BOUND/FLOW/FAIL/USER/DECS/FEAS all PASS for bounded visual delta. Timing labels must name race-start elapsed vs provider duration: panel caption sufficient for homogeneous basis, per-lane labels required if mixed. Do not infer actual completion order from unlike duration baselines. No new common-origin fields required for this observed-duration display. Numeric raw bands, null neutral state, gold automatic pick/green user check, red listening state and stable track/card layout satisfy guidance. Native visual acceptance remains pending; no builds/actions.
**2026-12-19 UI-COLOR-1 UX guidance COMPLETE:** Recommend one compact race panel above comparison grid within existing answerScroll, stable model-order lanes, common time axis and explicit seconds/completion rank; shorter time means faster. Reserve lane space through waiting/running/result, label pending/failure without inventing zero time. Keep per-card quality bar + numeric score separate from timing. Raw approved thresholds, unavailable score neutral with text. Preserve picked gold star versus user-chosen check distinction and accessible descriptions; green chosen check is a possible complementary treatment, never merge automatic/manual selection. Listening red mic retains textual Listening status. Use legible theme-aware text, color supplemental to labels/glyphs, stable cards/system fonts/existing controls and scrolling. Guidance sent Morpheus; no implemented-build or native-appearance approval.
**2026-12-18 COMPARE-1 design review COMPLETE:** APPROVE planning gate only. STORIES OUT/TEST/FAIL/SCOPE/SIZE/DESIGN all PASS; ARCH BOUND/FLOW/FAIL/USER/DECS/FEAS all PASS. Exact raw-score ties versus rounded equality are explicit; worker completion beats callback order with deterministic equal-time fallback. Available Jev probabilities are identified as signals rather than absolute quality. Registered aliases, start/finish run correlation, bounded outcome vocabulary and timing baselines make records interpretable without contents. Bounded local JSONL and no dashboard/new requests meet KISS; existing card order and choice locks preserved. Missing measurements and logging failure don't mislead or break comparison. No blocking HCI findings. Source/schema/privacy implementation awaits independent gates; no execution/native acceptance claimed.
**2026-12-18 WIN-4 design review COMPLETE:** APPROVE design only. ARCH BOUND/FLOW/FAIL/USER/DECS/FEAS = S/S/S/S/S/S. Shared workflows, per-provider unavailable guidance, before/after privacy and distinct unknown status, lock/late input guards, explicit copy recovery and unchanged accepted Qt UX are specified. STORIES OUT/TEST/FAIL/SCOPE/SIZE/DESIGN = S/S/S/S/S/S when read with the dated architecture delta. Editorial carry-forward: SAYSO-31 says cleaned passage replaces/follows original; revise to explicitly include Copy cleaned text recovery because architecture forbids append/delete. Resolved model question should be marked resolved inline. These are nonblocking wording consistency fixes; dated architecture states actual contract clearly. No build, UI launch, native acceptance or security verdict claimed.
**2026-12-12 latest owner waiting/result screenshots:** Previous source-ready review did not establish state-aware visual acceptance. Waiting bodies vanish because comparison DiffView visibility requires nonempty segments; recommend stable enabled-model answer body (~190 logical height) across waiting/working/error/result, placeholder inside single native border, Copy only for real text; off models may stay compact. Helpers need one smaller relative point-size/secondary-color role distinct from control labels/transcript, preserving text scale/DPR and clear errors. Latest left cleanup status/recovery clipped at ~1000x740 logical viewport: recommend status/relevant action before tall text body and obvious overflow; independent wide-mode left/right scrolling avoids moving comparisons to reach recovery. Sent conductor/Neo recommendations only, no source edits/tests/live actions or extra reports. Criteria: enabled answer bounds don't jump by state; normal body text remains readable at configured font/DPR2; status/recovery visible or clearly reachable without losing comparison context.

**2026-12-12 Material layout source re-check:** READY for relaunch/owner look, no critical findings. Current Main.qml now has uniform comparison widths/equal width hints/top alignment, one checkbox identity and native text-area boundary, bounded 380-logical controls plus margins, and tighter spacing with redundant GroupBoxes deleted. No new theme/components or behavior changes identified. Conductor reports 30 affected tests green including DPR2/font12/18 layouts. No tests or live rendering run by Smith; final appearance remains owner feedback.

**2026-12-12 actual Material screenshot guidance only:** Inspected owner image and `ui/qml/Main.qml`, `DiffView.qml`, `Settings.qml`; no app/source changes. Main defects: comparison GridLayout uses implicit-content column sizing (no uniformCellWidths) and cards lack top alignment, creating uneven widths and vertically centered Off card; GroupBox.title duplicates checkbox model name; nested card/text outlines add clutter. Recommend equal columns/top-aligned rows, one model header, one visual boundary; bound control column roughly 400–420 logical units in wide mode and give remainder to answers, tighten hero/form vertical spacing so Output arrives sooner. Current whole-content ScrollView can scroll hero/comparison heading out of view; do not infer absent labels from screenshot alone. Diff highlights remain semantically intact; postpone matching changes. Settings source-only concern: errors at bottom of scrolled form should stay visible beside fixed Save/Cancel. Acceptance: equal comparison columns within rounding, aligned row tops, one name per card, readable/no horizontal overflow at owner font/DPR2 and narrow layout; preserve selection/copy/choice/recovery behavior. User requests guidance, not implementation or another redesign.

**2026-12-11 theme investigation stopped on user steering:** No installation or UI implementation performed. Primary-source findings only: pip PySide bundles Qt and does not automatically consume host style plugins; Adwaita-Qt archived July 2026; qt-material 2.17 released April 2025 with last repo commit June 2025, no verified Qt 6.12 compatibility; QDarkStyle 3.2.3 released November 2023 and warns about Qt6 instability; pyqtdarktheme-fork 2.3.6 released March 2026 but requires Python <3.15, while project venv is Python 3.15.2. No theme selected or recommended. User is considering native platform toolkits; pause styling and defer to Morpheus shared-core/native-UI assessment. No further theme research unless requested.

**2026-12-11 direct UX consultation:** User clarified the concern is the whole UX, not fonts. Read-only source comparison found Qt's flat stack loses GTK grouping/hierarchy: recovery before Output, scrolling header, missing row subtitles, full-width output-copy action, empty comparison waiting state. Sent Neo/conductor exact old flow: fixed header → centered status/mic/meter/hint/pill → preferences group → Output header+copy/body → changes/recovery/status. No source edits/screenshots/live app runs. Secondary harmless no-visible-window font diagnostic: GNOME Noto Sans Bold 12 @wght=700, scale 1; fresh Qt Wayland Noto Sans 12 weight400/Fusion, logical DPI96/DPR2; QSS title20px/800 caption12px/buttons700. Family matches; typography overrides and weight mismatch are secondary to structural UX loss. Next: Neo restores existing GTK interaction hierarchy; review whole workflow against owner feedback, not font-only polish.

**Latest — 2026-12-10, re-scoped Linux parity:** Gates 1 and 2 APPROVE for planning only. Review evidence: `agents/smith/review_sprint6_parity.md`. STORIES OUT/TEST/FAIL/SCOPE/SIZE/DESIGN all PASS; ARCH BOUND/FLOW/FAIL/USER/DECS/FEAS all PASS. No live runs, no build acceptance. Preserve P1–P34, DRY R1–R7, owner-switch gate before deleting GTK. Nonblocking carry-forwards: command help/errors/timeouts, preview interruption/shared-settings disclosure and exact rollback, prototype focus/Enter/Escape issues, mid-session default microphone switch and notification replace/withdraw. Next: Switch threat gate, then Mouse replan; old Windows Phase 2a remains parked.

**Status:** Sprint 6 Gate 2 (`ARCH_SPRINT6.md`): APPROVE, 2026-12-10 (document review only). Handed to @Switch `*sec threat sprint-6`.
- `rubric ARCH: BOUND=S FLOW=S FAIL=A USER=A DECS=S FEAS=A`
- ADR-0019 (ctypes, not pynput) accepted on user grounds; owner should be told, since they asked for neutral packages.
- Non-blocking, check at build/Close: admin-window message (20.9) and password vs cannot-tell wording; silent pythonw import failure (25.5); default key taken from all apps; owner steps (new terminal, copy without venv/build, stt.env before Settings, update step); mic consent silence (20.6); capture error wording.
- Next for Smith: Sprint 6 Close `*user test`.

**Previous:** Sprint 6 Gate 1 (`USER_STORIES_SPRINT6.md`, Windows/Qt): APPROVE on re-check, 2026-12-10 (document review only, revision of 16:47:38).
- `rubric STORIES: OUT=A TEST=A FAIL=A SCOPE=A SIZE=S DESIGN=A`
- All five reject points resolved (20.9, 21.4, 22.3/22.5, key wording, 24.10). Handed to @Morpheus.
- Check at Gate 2: lock/user switch turns the mic off in toggle mode too; 20.9 retention and failure sound covered by tests here.
- Owner has not said whether they have Windows or need Cleanup there; nothing run on Windows.
- Next for Smith: Gate 2 UX review of the Sprint 6 architecture.

**Status:** Qt look spike (`spikes/qt_look/`) `*user review`: APPROVE for judging the look only, 2026-12-09. Not a pass for accessibility or Windows.
- Evidence: 18 PNGs, code, offscreen probes (no visible window). Recommend styled, with native title bar, following system light/dark.
- Port blockers to carry into any Qt story: unnamed switches/fields; no focus ring on Start/model/close; Esc/Enter close Settings; Adwaita icons missing on Windows; Win+Z clash (knowledge, untested).
- Next: owner's look verdict.

### Open: Settings panel
**Status:** Settings panel (server, key, models) `*user test`: REJECT, 2026-12-09 (code only, not run; owner rule).
- Blocking: `server_config.py:41-52` problems name STT_ variables and a file beside the Address/API key boxes. Proposed wording in CHAT.md; Neo also updates test_server_config, test_settings:143, guide:612.
- Optional: plainer MODELS_NOTE and model-name error; SERVER_NOTE "A new server needs its own API key."
- Next: re-check wording only, then approve.

### Previous task (Sprint 5 Close)
**Status:** Sprint 5 Close (`*user test` + `*user feedback`): APPROVE, 2026-12-08 (replacement OFF; evidence-based, not seen live).
- Basis: guide, code, test sources; Trin/Tank recorded test and lint results (I ran none). No live or screenshot check (owner rule).
- Guide and on-screen `fix` messages match the code. `rubric UAT: COVER=A STEPS=S FAIL=S DATA=S EVID=A`.
- Non-blocking: (1) Compare pick on a remembered-text fix drops the "check before pasting" warning; (2) some Gemini errors say "Cleanup ... original text" during a fix; (3) guide says First/Jev status names the pick, but not for `fix`.
- Unverified: real apps, clipboard while unfocused, italics appearance.

### Previous task (Sprint 5 combined re-check)
**Status:** Sprint 5 combined re-check (automatic BackSpace `fix`; stories + ARCH + ADR-0016): APPROVE, 2026-12-08.
- `rubric STORIES: OUT=S TEST=S FAIL=A SCOPE=S SIZE=A DESIGN=A`; `rubric ARCH: BOUND=S FLOW=S FAIL=A USER=A DECS=S FEAS=A` (document review only).
- Cypher's open point: keep the success cue for SENT; it is the normal success path. Guide Sounds table must say "fix sent, check it".
- Condition for NDOCK-17 build: 17.5 UNCERTAIN also plays the failure cue and notifies (no text).
- Note: 16.9 "Select the old text and paste" does not work in terminals; prefer "Delete the old text, then paste."
- Still held: if unfocused clipboard set fails, the paste copy returns to Cypher and Smith.
- Earlier Gate 2 conditions (uncertain outcome, story rewording) are resolved.

### Previous task (Sprint 5 Gate 2, superseded design)
**Status:** Sprint 5 Gate 2 (`ARCH_SPRINT5.md`, ADR-0016 Proposed): APPROVE, 2026-12-08.
- `rubric ARCH: BOUND=PASS FLOW=PASS FAIL=PASS USER=PASS DECS=PASS FEAS=PASS` (document review only).
- Accepted: replacement ships off; all-or-nothing is honest if the owner decides with that stated.
- Must resolve before NDOCK-17 build/Close check:
  1. Delete sent but unacknowledged (ARCH s7) returns `done(False)`: contract says nothing removed,
     and "Select the old text and paste" may be false. Needs its own outcome and copy, e.g.
     "Check your field: old text may be gone. Paste the correction."
  2. Cypher rewords 17.1/17.3/17.6 from per-app to all-or-nothing if spike step 0 confirms.
- If unfocused clipboard set fails, 16.8 returns to Cypher and Smith before build.
- Next for Smith: those two checks, then Sprint 5 Close live UX test.

### Previous task (Sprint 5 Gate 1)
**Status:** Sprint 5 Gate 1 (`USER_STORIES_SPRINT5.md`, voice `fix`): APPROVE on re-check, 2026-12-08.
- `rubric STORIES: OUT=PASS TEST=PASS FAIL=PASS SCOPE=PASS SIZE=PASS DESIGN=PASS`
- Rejection points A-E resolved; no cue for bare/unchanged `fix` accepted. Document review only.
- Next for Smith: Gate 2 UX review of Morpheus's Sprint 5 architecture.

## Previous task (Sprint 4)
**Status:** Sprint 4 Close (`*user test Sprint 4` + `*user feedback`, Task C.3): APPROVE, 2026-12-08
- Desktop check: `org.gnome.ScreenSaver.GetActive` returned `(false,)` (unlocked).
- Executed `bobp make test`: **325 passed, 1 skipped, 29 warnings in 10.13s**, 90% total coverage (including all 14 real-GTK tests in `tests/test_cleanup_window.py`, 0 skipped).
- Executed isolated end-to-end UX probes (`venv/bin/python`, isolated temp dirs, zero live LLM/Jev calls, no `make run`/`install`, no `~/.config/nerd-dock/` mutation):
  - `COMMAND: parse_command 21-case probe | EXPECTED: triggers stripped, bare prompt empty, compounds/filenames/mid-sentence stay CLEANUP | ACTUAL: 21/21 exact match | HCI HEURISTIC: Error prevention & Consistency | VERDICT: PASS`
  - `COMMAND: CleanupMode + synthetic entry + real GTK NerdDockWindow/TranscriptView multi-line prompt | EXPECTED: Evaluating prompt…, context="" stripped, Answer inserted., diff=(), vadj=0.0 line 1 after append scroll | ACTUAL: all verified live on GTK | HCI HEURISTIC: Visibility of system status & Aesthetic/minimalist design | VERDICT: PASS`
  - `COMMAND: Identical-echo prompt, bare prompt, unavailable preview Copy answer, moved-on quiet recovery, non-trigger cleanup, private-field guard | EXPECTED: never "No edits needed.", explicit bare-prompt error, "Copy answer" clipboard recovery, quiet moved-on status, private-field skip before parse | ACTUAL: all 6 sub-probes matched | HCI HEURISTIC: User control & Help users recognize/recover from errors | VERDICT: PASS`
  - `COMMAND: FirstCleaner + BestCleaner (Jev) + Comparison + real GTK ComparePane | EXPECTED: zero duplicate model calls, plain untagged SAME boxes, 1-distinct Jev skip, loud Jev failure, click-to-choose updates Output text/clipboard/CHOSEN green outline/prompt status, drag-select suppresses choose | ACTUAL: all verified live on GTK | HCI HEURISTIC: Flexibility/efficiency & Recognition rather than recall | VERDICT: PASS`
  - `COMMAND: Compact 420x840 layout + Cleanup subtitle + USER_GUIDE.md cross-check | EXPECTED: controls fit without scrolling, subtitle matches, USER_GUIDE documents field-context exclusion rationale & SEC-010 #7 | ACTUAL: verified | HCI HEURISTIC: Help and documentation & Consistency | VERDICT: PASS`
- Rubrics:
  - `rubric UAT: COVER=S STEPS=S FAIL=S DATA=S EVID=S` (`docs/sprints/UAT_PLAN_SPRINT4.md`)
  - `rubric LESSON (Verify tool-less CLI sandboxing): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
  - `rubric LESSON (Reset Gtk.TextView vadjustment): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
  - `rubric LESSON (Locked GNOME Wayland sessions): WHEN=PASS WHAT=PASS RULE=PASS CAUSE=PASS PLACE=PASS`
- Non-blocking UX polish notes (for Sprint 4 retro / backlog):
  1. `docs/USER_GUIDE.md` Sounds table line 116 ("Cleanup improved the text") could also note prompt answer insertion plays `audio-volume-change`.
  2. `nerd_dock/compare_pane.py` tooltips (`Copy <name>'s text`, `<name> is the chosen cleanup model`) stay generic/cleanup-phrased in prompt mode (clear, low friction).
- Checked off Task C.3 in `task.md`; handed off to `@all *sprint retro`.

### Prior Sprint 4 Gates (2026-12-08)
- Sprint 4 Gate 2 (`ARCH_SPRINT4.md`, `ADR-0014`, `ADR-0015`): APPROVE — `rubric ARCH: BOUND=S FLOW=S FAIL=S USER=S DECS=S FEAS=S` (all 3 non-blocking notes verified delivered at Close).
- Sprint 4 Gate 1 (`USER_STORIES_SPRINT4.md`): APPROVE — `rubric STORIES: OUT=S TEST=S FAIL=S SCOPE=S SIZE=A DESIGN=A`.

## Previous task (2026-12-05)
**Status:** Sprint 3 close: APPROVE (evidence-based, not seen live)
- Basis: code, `make test` 202 pass/1 skip, offline fake-model probes, user guide, owner's
  "that's working really well". App not run by instruction; settings-file error paths and
  post-review fixes untried live.
- rubric UAT: COVER=A STEPS=A FAIL=A DATA=A EVID=A
- LESSON: portal release PASS, fix-the-bug PASS, GTK polling PASS; dictated-musing FAIL
  (WHAT, CAUSE, PLACE weak) -> Oracle.
- Added B38-B44 to docs/sprints/BACKLOG_SPRINT3.md; B38 first among them.

## Earlier task (2026-12-02)
**Status:** UX correction APPROVE — compact layout verified and installed
**Assigned to:** Smith
**Started:** 2026-12-02

### Task Description
Compact the dictation window: status page dominates height, settings/help clip,
and Hold mode exposes a disabled mic-on button that conflicts with the shortcut.
Earlier source checks verified widget behavior but missed default-size allocation.
Use compact status, labelled native switch rows, shorter guidance, and a pinned
Quit control with scrolling only as a fallback for small windows/recovery.

Delivered: small48px mic/status header, native actionable SwitchRows with short
subtitles, default420x400, pinned header Quit. Hold+micOff hides irrelevant Start;
Stop remains available while listening. Removed oversized StatusPage/verbose text.
Actual GTK default and360x380recovery window rendered; full-row Cleanup activation
toggles action state after GTK transition. Image inspected: build/ux-default.png.
Allocation regression was red on original layout, green after correction; both
settings+Quit fit without default scrolling. Full105tests passed,1opt-in real-model
test skipped; lint passed, window100%covered. Existing Quit lifecycle tests pass.

Live UX probes (2026-12-02):
- COMMAND: native GTK 420x400 render/allocation | EXPECTED: settings fit |
  ACTUAL: both SwitchRows and Quit fit, screenshot inspected | HCI: visibility |
  VERDICT: PASS.
- COMMAND: native GTK 360x380 with recovery | EXPECTED: window remains usable |
  ACTUAL: size retained, recovery visible in scrollable content | HCI: flexibility |
  VERDICT: PASS.
- COMMAND: Hold+micOff/on and toggle mode widget probes | EXPECTED: relevant
  controls only | ACTUAL: Start hidden in Hold idle, Stop while listening |
  HCI: consistency | VERDICT: PASS.
- COMMAND: actual Cleanup SwitchRow.activate, GTK event loop | EXPECTED: action
  changes | ACTUAL: on/off states reflected; persistence test passes |
  HCI: user control | VERDICT: PASS.
- COMMAND: bobp make run then Quit and installed gapplication launch | EXPECTED:
  current usable UI | ACTUAL: fresh compact window, saved Hold/cleanup settings,
  Quit exit0, installed app reopened | HCI: recovery/discoverability | VERDICT: PASS.

### Progress
- [x] STORIES: OUT=A TEST=A FAIL=S SCOPE=A SIZE=A DESIGN=A.
- [x] Three bounded outcomes have explicit dependencies and observable failure paths.
- [x] Gate 2 ARCH: BOUND=A FLOW=S FAIL=S USER=S DECS=A FEAS=A.
- [x] Architecture distinguishes processing from listening, leaves live text on
  failures and requires explicit recovery when automatic replacement is unsafe.
- [x] SEC-004 revision reviewed: Cleanup-on native inline preview remains visible
  while speaking and commits once after cleanup; default-off immediate commits.
  The owner asked visible words, not a requirement to destructively edit already
  committed text. Window/help must explain the preview timing and fallback.
- [x] Live source UAT is complete separately from the earlier specification reviews.
- [x] Final actual GTK app/window and private native client/controller/Gemini
  receipt reconciled: visible words, correction, failure/navigation/focus once,
  no other-field mutation and explicit recovery. See sprint2_acceptance.md.
- [x] UAT COVER=A STEPS=A FAIL=S DATA=S EVID=A; no source UX blockers.

### Blockers
None

### Oracle Consultations
None yet

## Next Steps
- **Cold-start unpack plan (working tree clean on `main` at `23b0c4c`, `v1.0.0` at `c86181c`):**
  1. Read tail of `agents/CHAT.md` and `agents/smith/state.md` to confirm whether the user started a new sprint/feature (e.g., slash codewords or per-text-box cleanup history) or reported live acceptance results.
  2. If running Sprint 10 Gate 1/2 (`*user review` / `*user feedback`), inspect `docs/sprints/USER_STORIES_SPRINT10.md` / `ARCH_SPRINT10.md` and score against `STORIES` / `ARCH` rubrics in `agents/templates/`.
  3. If owner reports live checks on `v1.0.0`, verify remaining untried UX items: Linux mid-download **Cancel**, `sayso tui` uncached `Space` pilot press, compact 420px `outputDraft` wrapping/scrolling up to 4000 chars, 5-min limit w/ Hold held, and **Windows `win_amd64` / Python 3.14** (`tinyasr==0.3.0` + `av==19.1.0` install, download/cancel/offline/`check_private_file`, 16 kHz CPU dictation, draft, Settings switch, `SEC-014` UIA password suppression on `draft`).
  4. Non-blocking UX backlog items to keep in view: share `modelStatusText(model)` (`sayso/ui/qml/Main.qml:35`, `Settings.qml:18`) from `presentation.py`, cap/scroll `outputDraft` if 4000-char drafts overflow 420px layout, and `Dictation.clear_error_if()`.
- UX-REVIEW-1: Present report/mockup to owner, obtain design feedback before implementation per task; route feasibility to Morpheus and accepted scope through Mouse. Synthetic HTML is not Qt appearance proof. Existing running app untouched. Use real native owner retry after implementation gates.
- UI-COLOR-4: Neo traces initial comparisonModel population and corrects smallest confirmed boundary; adjust shared readable typography and compact toolbar without arbitrary body/control shrinking. Acceptance: first-open Compare shows all configured model names/Off states; no speech needed; waiting→working→result retains identity/track origins; metrics readable at native scale; larger font/short/narrow windows scroll rather than clip controls. Owner visual retry needed after conductor-coordinated launch.
- UI-COLOR-3: Neo implements owner-directed task; independent source/geometry checks verify paired alignment, metric ownership, null/failure labels and retained card controls. Conductor handles native visual retry. No additional design work needed unless a concrete defect appears.
- UI-COLOR-1: Morpheus finalizes shared typed display contract and Neo implements. Verify scores at .3/.7 raw boundaries (rounded-only equality does not change bands), null score/status, common timing units, narrow/large-font lane labels and light/dark contrast. Preserve picked/chosen distinction and owner accepted layout. Final native appearance remains owner review.
- COMPARE-1: Switch reviews content exclusion and bounded sink; Neo implements after gates. Acceptance should keep record location/rotation/units documented next to schema, avoid presenting group race offsets as pure model duration, and verify user-choice lock remains unchanged. No extra UI needed. Final evidence from focused tests, not this design approval.
- WIN-4: conductor routes Switch design gate; Morpheus/Cypher aligns SAYSO-31 wording with copy-only safe recovery. Implementation must show password versus unknown status, actionable missing-provider guidance and explicit correction-copy action. Final usable/native parity requires actual owner checks; this design review does not approve a build.
1. Conductor sends `@Switch *sec threat docs/sprints/ARCH_SPRINT6_PARITY.md`, then Mouse replaces old Windows phases with Linux phases 0–7. No additional user decision needed for this planning gate.
2. At screen phase reviews use `agents/smith/review_sprint6_parity.md` carry-forwards. Do not approve owner-only desktop checks without evidence or run live tests without authorization.

### Immediate Next Action
None for Sprint 5; re-test if replacement is ever enabled.

### Waiting On
- Owner's try of `fix` and risk decision (NDOCK-15/17)

---
*Last updated: 2027-01-01*

- 2026-12-09 Sprint 5 fix amendment (local find-replace) Gate 1+2: APPROVE, docs only. rubric STORIES: OUT=A TEST=A FAIL=S SCOPE=A SIZE=A DESIGN=S; ARCH: BOUND=A FLOW=A FAIL=S USER=S DECS=A FEAS=A. Seven non-blocking notes in CHAT.md.
