# Sprint 6 Task Board: SaySo on Windows (Qt)

*   **Goal**: A person on Windows can talk and see their words typed into the app they are working in, starting with a key or by holding it, from a Qt window. Linux users notice no change.
*   **Tier**: Tier 1 (Major)
*   **Branch**: `main` (per `docs/SDLC.md` §6; agents do not commit, push, install or release unless the owner asks)
*   **Status**: Approved by Morpheus (Step 3a, 2026-12-10), with corrections made in this file
*   **Inputs**:
    *   Stories: `docs/sprints/USER_STORIES_SPRINT6.md` (`STORY-SAYSO-19`..`26`)
    *   Architecture: `docs/sprints/ARCH_SPRINT6.md`, ADR-0018..0020 (Proposed)
    *   Security: `agents/switch/reviews/sprint6.md#windows-design` (C1-C3, H1-H8), SEC-014, SEC-015, SEC-007
    *   Gates passed: Smith Gate 1 and Gate 2 (notes 1-6 in `agents/CHAT.md`, 2026-12-09 16:53); Switch design gate, no blocking findings
*   **Standing rules**:
    *   Nothing in this team's environment runs Windows. A passing test is not evidence that a Windows call works. Unreported [Windows] criteria are "built, not verified on Windows".
    *   `STORY-SAYSO-26` is checked in every phase: `bobp make test && bobp make lint` pass, no existing test removed or weakened, no new Linux runtime dependency, the Linux entry point loads no `sayso.win` or `PySide6`, `sayso.win` imports with `gi` blocked. The only shared files that change are `stt_stream.py`, `main.py`, `pyproject.toml` and `server_config.py` (empty `legacy_file` means none); anything else goes to Morpheus first.
    *   No agent probes the owner's apps.

---

## Stage 0: SDLC Gate (Blocker)

- [x] **Task 0.1 (`L1`):** Verify `docs/SDLC.md` exists. (*Owner: Mouse | Trace: N/A, sprint gate | Verification: `test -f docs/SDLC.md` passed 2026-12-10*)

### Design amendments (before Phase 0 declares dependencies; required before Phase 2a)

- [x] **Task 0.2 (`L3`):** Amend ARCH_SPRINT6 and ADR-0020: SEC-014 (`NOT_PASSWORD` definition, same element and window before and after, probe at Start or key press); SEC-015 (the three stop-typing conditions); C1-C3; H1's character filter in §5; SEC-007 bounds and Linux-only markers for `openai` and `typesafe-sdk`; Smith's Gate 2 notes 1, 2, 3 and 6. Record ADR-0018..0020 in `docs/DECISIONS.md`. *(Done 2026-12-10: ARCH amended, ADRs recorded as Proposed. Switch confirmed with corrections the same day; accepted by Morpheus.)* (*Owner: Morpheus | Trace: SEC-014, SEC-015, SEC-007 | Verification: inspect ARCH §3-§7 and `docs/DECISIONS.md`; Switch confirms SEC-014/015 wording in `agents/CHAT.md`*)
- [ ] **Task 0.3 (`L1`):** Story notes: tag 20.9 and 22.3 retention and once-only sound [Both]; the lock rule (21.4) applies in toggle mode too; drop the "`@Switch` to confirm" notes now confirmed, adding C1-C3; 20.2: words arriving after stop are typed only while the same window is still in front, else kept (SEC-015). Does not block coding. (*Owner: Cypher | Trace: STORY-SAYSO-20, 21, 22 | Verification: inspect the stories*)

---

## Sprint Execution Phases

### Task complexity levels

| Level | Observable task characteristics | Expected execution shape |
|---|---|---|
| **L1, bounded** | One clear deliverable; known pattern; one component or artifact; no unresolved dependency or design choice. | Complete directly; smallest relevant check. |
| **L2, multi-step** | Several connected steps or files in one bounded area; clear acceptance; established patterns. | Sequence the steps; verify the stated acceptance. |
| **L3, cross-boundary** | Multiple components, an external interface, meaningful ambiguity, or a consequential trade-off. | Resolve the trade-off; verify integration and failure cases. |
| **L4, systemic** | Broad or high-impact change, substantial uncertainty, or difficult-to-reverse consequences. | Stage delivery; define mitigation and evidence at each gate. |

Each phase has up to three build tasks, followed by its gates.

### Phase 0: Build environment (Tank)
*Phase goal: The project can declare, test and package a Windows part without changing what Linux installs.*

- [x] **Task P0.1 (`L2`):** *(Done 2026-12-10: wheel contains `sayso/win/`; Linux resolve 20 packages before and after, no version change.)* Declare dependencies with Morpheus's bounds and markers (ARCH §7: `PySide6-Essentials>=6.8,<7` for `win32` and `dev`; `sounddevice>=0.5,<0.6`, `comtypes>=1.4,<2` for `win32`; `openai`, and `typesafe-sdk>=0.7,<0.8`, marked `sys_platform != 'win32'`); add an empty `sayso/win/__init__.py` and list `sayso.win` in `[tool.setuptools].packages`. (*Owner: Tank | Trace: STORY-SAYSO-25 AC7, 26 AC2; SEC-007 | Verification: `bobp make setup`; a built package contains `sayso.win`; its Linux dependency metadata adds nothing; nothing installed on the owner's system*)
- [x] **Task P0.2 (`L3`):** *(Done 2026-12-10: PySide6-Essentials 6.12.1 on Python 3.15.2; one pytest process, 700 passed, 1 skipped; lint passes.)* Prove the test run with PySide6 on this Python: offscreen Qt smoke test and the real-GTK tests in one pytest process, or a second invocation inside `test`. If PySide6 will not install on this interpreter, stop and escalate to Morpheus (this would not block Phase 1). (*Owner: Tank | Trace: ARCH_SPRINT6 §7 | Verification: `bobp make distclean`, then `bobp make setup && bobp make test && bobp make lint`*)
- [ ] **Task P0.3 (`L2`):** *(Edited 2026-12-10, uncommitted; waiting for the owner's approval.)* `docs/SDLC.md`: Windows toolchain and install without `make`, the dev-only Qt dependency, known deviation "Windows behaviour is not verified by any gate", and the stale `requires-python` value. This is a mechanism change: needs the owner's approval (§6). (*Owner: Tank | Trace: ARCH_SPRINT6 §7 | Verification: inspect `docs/SDLC.md`; Last verified line updated*)
- [x] **Task P0.4 (`L1`):** *(Done 2026-12-10: `security gate (phase 0): No blocking findings`; gitleaks clean on history and uncommitted files; pip-audit clean for Windows and Linux resolutions.)* Security pass on the declared dependencies. (*Owner: Switch | Trace: SEC-007; 25.7 | Verification: `bobp make security-scan` and Windows-resolution audit; `security gate (phase 0): ...` in `agents/CHAT.md`*)
- [x] **Task P0.5 (`L1`):** *(Done 2026-12-10: APPROVE. P0.3 stays open for the owner's approval; Tank first corrects the SDLC line that still calls `sayso/win/` empty.)* Review of Phase 0. (*Owner: Morpheus | Trace: ARCH_SPRINT6 §7 | Verification: verdict in `agents/CHAT.md`*)

### Phase 1: The trial (typing and the hold key)
*Phase goal: The owner can learn on a Windows machine whether typing under a held key is safe, with nothing installed but Python.*

- [x] **Task 1.1 (`L3`):** *(Done 2026-12-10: `keys.py`, `native.py`; stand-in libraries with real C prototypes check marshalling and the 40-byte `INPUT` on Linux. No Win32 call has run on Windows.)* Test first: `sayso/win/keys.py` (candidates `F9`, `Pause`, `Ctrl+Alt+Space`; names; H1 filter; UTF-16 units) and `native.py` (type one word per `SendInput`, claim and read the key, describe the foreground window; any failed elevation check means elevated). (*Owner: Neo | Trace: STORY-SAYSO-19 AC2, AC5; 20 AC3; ADR-0019; H1, H6 | Verification: `bobp make test && bobp make lint`; tests show `INPUT` is 40 bytes, call order on a fake library, import with `gi` blocked, standard library only*)
- [x] **Task 1.2 (`L3`):** *(Done 2026-12-10: `trial.py`; steps and report form in `docs/WINDOWS_TRIAL.md`. Nothing run on Windows.)* Test first: `sayso/win/trial.py` (sample at most once per activation, same filter, no socket, no file write, says which keys it could not take, says F9 is taken from every app while it runs) and written steps from a bare Windows machine to the running trial, including a new terminal after `winget`, copying without `venv/` or `build/`, and a report form for each key and app. (*Owner: Neo | Trace: STORY-SAYSO-19 AC1-5; H7; Smith notes 3, 4 | Verification: `bobp make test && bobp make lint`; inspect the steps*)
- [x] **Task 1.3 (`L2`):** *(Run 2026-12-10: FAIL, D1 guide hold time, D2 false stuck-modifier line; `docs/sprints/UAT_PLAN_SPRINT6.md`. Both fixed by Neo; closed on Trin's D2 test with `make test` and `make lint` passing. Trin did not re-run the UAT; D1 is a guide change with no test.)* UAT of the [Here] parts of STORY-SAYSO-19. (*Owner: Trin | Trace: STORY-SAYSO-19 AC2, AC4, AC5 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [x] **Task 1.4 (`L2`):** *(Done 2026-12-10: `security gate (phase 1): No blocking findings`; gitleaks clean on history and uncommitted files; 68 trial tests pass; nothing run on Windows.)* Security review: only own keys read, no hook, H1, H6, H7. (*Owner: Switch | Trace: 19 AC4; H1, H7 | Verification: `security gate (phase 1): ...` in `agents/CHAT.md`*)
- [x] **Task 1.5 (`L2`):** *(Done 2026-12-10: APPROVE; D1 and D2 fixes checked. Carry-overs are under Tasks 2.1 and 2.8.)* Code review against ARCH_SPRINT6 and ADR-0019. (*Owner: Morpheus | Trace: ADR-0018, ADR-0019 | Verification: verdict in `agents/CHAT.md`*)

#### Owner try 1 (after Phase 1; does not block Phase 2a or 2b)

- [ ] **Owner 1:** Run the trial and report, for each key in Notepad, a browser text box, a code editor and a terminal: text exact, shortcut or menu triggered, release noticed, modifier stuck. (*Owner: User | Trace: STORY-SAYSO-19 AC3, AC6; 21 AC3*)
- [ ] **Task 1.6 (`L2`):** Record the result in the stories and ARCH, and set the default key. If release is missed or the key reaches apps: Morpheus revisits ADR-0019 (keyboard hook) and Switch re-reviews the design. If typing under a held key is unsafe: ask the owner about typing on release (not built unless asked). (*Owner: Morpheus | Trace: STORY-SAYSO-19 AC6; ADR-0019 | Verification: result recorded; waits on Owner 1*)

*What depends on Owner 1:* the default key (`F9` is provisional until then), whether hold-to-talk types as words arrive, and whether the key and typing code from Phase 1 survives. Without it, Phase 3 is built as designed and stays unverified.

### Phase 2a: Words are typed and kept safely (no window yet)
*Phase goal: The rules for what is typed, kept and refused are complete and tested with fakes. Needs Task 0.2.*

- [ ] **Task 2.1 (`L3`):** Test first: `delivery.py` (word handler contract, one worker, H1 filter before typing and Output text, 256-character word and 500-word queue caps, one `SendInput` per word, ARCH §4 table, C1, C2, a reason for each "not kept" and "not typed", failure sound once per dictation for any word not typed except with SaySo in front, no words or key logged). Drive a whole dictation through the fake server. (*Owner: Neo | Trace: STORY-SAYSO-20 AC2-4, AC8-10; 22 AC2, AC4; C1, C2, H1 | Verification: `bobp make test && bobp make lint`*)
    *   From the Phase 1 review: `Native.type_text` must report how many events Windows took (none and some differ for C1); `foreground()` must say whether the window is SaySo's own (C2); keep the 256 cap on the word, so it cannot cut off the separator added after it.
- [ ] **Task 2.2 (`L3`):** Test first: `password.py` with SEC-014 and H5 (`CUIAutomation8` with timeouts, MTA on the worker, no cached or late result; a bare window or pane is `UNKNOWN`), its use before and after typing (same element and window, else not kept) and the warm-up probe at `begin()` (ARCH §4). (*Owner: Neo | Trace: STORY-SAYSO-22 AC1-3; ADR-0020; SEC-014, H5 | Verification: `bobp make test`; a fake automation object gives `UNKNOWN` for every non-answer*)
- [ ] **Task 2.3 (`L3`):** Test first: SEC-015 (a) and (c): a word typed after the mic stopped (including a stream that ends by itself: `finish()` records the window if `release()` never ran) with a different foreground window, or more than 5 s after it arrived, is not typed (checked again just before `SendInput`), is kept per the rules and is reported. Condition (b), lock, is Task 3.2. (*Owner: Neo | Trace: STORY-SAYSO-20 AC2; SEC-015 | Verification: `bobp make test`; fake foreground and clock, one test per condition*)
- [ ] **Task 2.4 (`L3`):** UAT of the delivery table, password rules and late words. (*Owner: Trin | Trace: STORY-SAYSO-20, 22 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [ ] **Task 2.5 (`L3`):** Security review: SEC-014, SEC-015, C1, C2, H1, H5, H6. (*Owner: Switch | Trace: SEC-014, SEC-015 | Verification: `security gate (phase 2a): ...` in `agents/CHAT.md`; findings updated*)
- [ ] **Task 2.6 (`L2`):** Code review against ARCH_SPRINT6 §4-§5 and ADR-0020. (*Owner: Morpheus | Trace: ADR-0020 | Verification: verdict in `agents/CHAT.md`*)

### Phase 2b: A first dictation (minimal app)
*Phase goal: `sayso` on Windows opens a small window; Start and the key (toggle) dictate into the focused app, with the server from `stt.env`.*

- [ ] **Task 2.7 (`L3`):** Test first: `capture.py` (24 kHz mono PCM16, `b""` after 2 s of silence, `kill()` closes synchronously), the optional `open_capture` in `stt_stream.py`, `sounds.py`, microphone name. Capture errors say what to do on Windows, never `pulseaudio-utils`. (*Owner: Neo | Trace: STORY-SAYSO-20 AC5-7; H4; Smith note 6 | Verification: `bobp make test && bobp make lint`; Linux default unchanged*)
- [ ] **Task 2.8 (`L3`):** Test first: `talk.py` (toggle only), `app.py` (all `Dictation` calls on the GUI thread, setup problems including microphone consent, settings load from the per-user path only with `legacy_file=""` in `server_config.load` and an empty or relative path refused, log file never DEBUG, quit releases key and microphone) the `win32` dispatch in `main()`, and `sayso/win/__main__.py`, which reports an import failure with a Win32 message box. (*Owner: Neo | Trace: STORY-SAYSO-20 AC1, AC6; 25 AC4; H2, H3 | Verification: `bobp make test && bobp make lint`; test that key and words are absent from `sayso.log`*)
    *   From the Phase 1 review: `Native.pressed()` is for the trial only, since Qt owns the message loop. Read `WM_HOTKEY` in a native event filter, with the parsing in `native.py`.
- [ ] **Task 2.9 (`L3`):** Minimal `window.py`: state, level, microphone name, Start/Stop, Output text with Copy, "not kept" messages ("password box" and "could not tell" worded apart) and "not typed" messages (administrator window, focus moved, too late), hint naming the key (no key named if not taken) and, after Start, "click where you want to type". No controls Windows lacks. Owner steps give the `stt.env` lines. (*Owner: Neo | Trace: STORY-SAYSO-20 AC1, AC4, AC8-10; 22 AC5; Smith notes 1, 3, 4 | Verification: `bobp make test` (offscreen); a pure state-to-text function tested without a window*)
- [ ] **Task 2.10 (`L3`):** UAT of the [Here] parts of STORY-SAYSO-20 and 22 end to end. (*Owner: Trin | Trace: STORY-SAYSO-20, 22, 26 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [ ] **Task 2.11 (`L3`):** Security review: H2, H3, H4 (capture), the shared-file diff. (*Owner: Switch | Trace: H2-H4 | Verification: `bobp make security-scan`; `security gate (phase 2b): ...` in `agents/CHAT.md`*)
- [ ] **Task 2.12 (`L2`):** Code review against ARCH_SPRINT6. (*Owner: Morpheus | Trace: ADR-0018 | Verification: verdict in `agents/CHAT.md`*)

#### Owner try 2 (after Phase 2b; does not block Phase 3-5 coding)

- [ ] **Owner 2:** First real dictation. Then: password box in a browser (right after opening it) and a Windows sign-in style dialog; an administrator window; microphone access turned off (does it ever read "Mic on" with silence?); switch window right after stopping. Until Phase 3, locking the screen does not stop the microphone. (*Owner: User | Trace: STORY-SAYSO-20 AC1-9, 22 AC1; SEC-014, SEC-015*)

*What depends on Owner 2:* whether SEC-014 holds in real apps (a kept password word is a fix before close, and no Windows support claim), whether the microphone consent check works, and whether capture and password detection work at all. A failure opens a fix loop on this phase.

### Phase 3: Hold to talk
*Phase goal: Holding the key talks; the microphone cannot stay open across a lock.*

- [ ] **Task 3.1 (`L3`):** Test first: hold mode in `talk.py` (30 ms release polling of own keys only, release while connecting, press while on does nothing, remembered **Hold to talk** switch, hint) and fallback to toggle with a banner when the key cannot be taken. (*Owner: Neo | Trace: STORY-SAYSO-21 AC1, AC2, AC4, AC5 | Verification: `bobp make test && bobp make lint`*)
- [ ] **Task 3.2 (`L3`):** Test first: lock, user switch, disconnect and suspend call `Dictation.stop()` in both modes; a failed `WTSRegisterSessionNotification` is reported; no queued word is typed after a lock (SEC-015 b). (*Owner: Neo | Trace: STORY-SAYSO-21 AC4; SEC-015, H4 | Verification: `bobp make test && bobp make lint`*)
- [ ] **Task 3.3 (`L2`):** UAT of STORY-SAYSO-21. (*Owner: Trin | Trace: STORY-SAYSO-21 AC1-5 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [ ] **Task 3.4 (`L2`):** Security review: open microphone cases, H4, SEC-015 (b), only own keys polled. (*Owner: Switch | Trace: SEC-015, H4 | Verification: `security gate (phase 3): ...` in `agents/CHAT.md`; SEC-015 updated*)
- [ ] **Task 3.5 (`L2`):** Code review. (*Owner: Morpheus | Trace: STORY-SAYSO-21 | Verification: verdict in `agents/CHAT.md`*)

#### Owner try 3 (after Phase 3)

- [ ] **Owner 3:** Hold to talk in the four apps; lock the screen and switch user while the microphone is on. (*Owner: User | Trace: STORY-SAYSO-21 AC1, AC3, AC4*)

*What depends on Owner 3:* any claim that hold-to-talk works. Nothing later is blocked.

### Phase 4: Settings, look, accessibility
*Phase goal: The window is set up without editing a file and works with keyboard and screen reader.*

- [ ] **Task 4.1 (`L3`):** Test first: `settings.py` (address, hidden key, same check and save rules, nothing for models or names, Enter saves or says why not, Esc with edits asks). (*Owner: Neo | Trace: STORY-SAYSO-23 AC1-5; 24 AC4; H3 | Verification: `bobp make test && bobp make lint`*)
- [ ] **Task 4.2 (`L3`):** `theme.py` and layout from the styled screenshots in `spikes/qt_look/screenshots/`: native title bar, light, dark and accent, contrast computed by test, shipped icons with attribution (added to package data), Segoe UI fallback, no system paths, maximum content width, scroll area. (*Owner: Neo | Trace: STORY-SAYSO-24 AC3, AC5-10 | Verification: `bobp make test && bobp make lint`; built package contains the icons*)
- [ ] **Task 4.3 (`L2`):** Keyboard order, visible focus ring and accessible names on every control, including each window's close button; state as text. (*Owner: Neo | Trace: STORY-SAYSO-24 AC1, AC2 | Verification: `bobp make test` (offscreen)*)
- [ ] **Task 4.4 (`L3`):** UAT of STORY-SAYSO-23 and 24. (*Owner: Trin | Trace: STORY-SAYSO-23, 24 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [ ] **Task 4.5 (`L2`):** Security review: key shown only on request, settings path and save (H3), `http://` case. (*Owner: Switch | Trace: STORY-SAYSO-23; H3 | Verification: `security gate (phase 4): ...` in `agents/CHAT.md`*)
- [ ] **Task 4.6 (`L2`):** Code review. (*Owner: Morpheus | Trace: STORY-SAYSO-23, 24 | Verification: verdict in `agents/CHAT.md`*)

#### Owner try 4 (after Phase 4)

- [ ] **Owner 4:** Look in light and dark with your accent colour, Narrator, 1366x768 and 150%/200% scaling, settings survive a restart. (*Owner: User | Trace: STORY-SAYSO-23 AC3; 24 AC1, AC2, AC5, AC7-10*)

*What depends on Owner 4:* the look being accepted and the screen reader claim.

### Phase 5: Install, start and guide
*Phase goal: Install in a few steps, start from the Start menu, one running copy, and never a silent failure.*

- [ ] **Task 5.1 (`L2`):** Test first: `start_menu.py`, `sayso setup` on Windows (`pythonw.exe -P -m sayso.win`, no elevation, no `uiAccess`). (*Owner: Neo | Trace: STORY-SAYSO-25 AC1, AC2; H6 | Verification: `bobp make test && bobp make lint`*)
- [ ] **Task 5.2 (`L3`):** Test first: one instance (`QLockFile`, `QLocalServer` per H8), startup failure message box (Qt, or Win32 if Qt will not import) with no key or words in it. (*Owner: Neo | Trace: STORY-SAYSO-25 AC3-5; H2, H8; Smith note 2 | Verification: `bobp make test && bobp make lint`*)
- [ ] **Task 5.3 (`L2`):** Windows guide: install, update, remove, where settings are, limits (administrator windows and C3, password boxes: audio still goes to the server and undetected apps exist, a window that takes focus gets the words, `http://` not encrypted, the key is taken from every app while SaySo runs). (*Owner: Neo | Trace: STORY-SAYSO-25 AC1, AC6; 20 AC9; 22 AC6; 23 AC4; C3; Smith notes 3, 4 | Verification: inspect the guide against this list*)
- [ ] **Task 5.4 (`L2`):** UAT of STORY-SAYSO-25. (*Owner: Trin | Trace: STORY-SAYSO-25 AC1-7 | Verification: verdict and evidence in `docs/sprints/UAT_PLAN_SPRINT6.md` and `agents/CHAT.md`*)
- [ ] **Task 5.5 (`L2`):** Security review: H2, H6, H8, guide disclosures. (*Owner: Switch | Trace: STORY-SAYSO-25; H6, H8 | Verification: `security gate (phase 5): ...` in `agents/CHAT.md`*)
- [ ] **Task 5.6 (`L2`):** Code review. (*Owner: Morpheus | Trace: STORY-SAYSO-25 | Verification: verdict in `agents/CHAT.md`*)

#### Owner try 5 (after Phase 5)

- [ ] **Owner 5:** Install from nothing, start from the Start menu, start a second time, quit, remove. (*Owner: User | Trace: STORY-SAYSO-25 AC1-5*)

*What depends on Owner 5:* releasing or advertising Windows support (not before it passes).

---

## Owner decisions (none blocks Phase 0 or 1 coding)

| Decision | Assumed until answered | What it affects |
|---|---|---|
| A Windows machine, its version, and how a build reaches it | You copy the checkout over (without `venv/`, `build/`); agents do not push | Every owner try |
| Cleanup, `prompt`, `fix` on Windows this sprint, and which model | No, dictation only | Scope; a yes is new stories and design |
| What "needs work" meant for the look | Smith's findings (STORY-SAYSO-24) | Phase 4 |
| Linux keeps its GTK window | Yes | Scope |
| Approve the `docs/SDLC.md` change (and `Taskfile.yml` if a second test run is needed) | Made in the working tree, not committed until approved | Sprint close |

---

## Stage 3: Sprint Closeout

*The sprint may close with owner tries open; it is then reported as "built, not verified on Windows".*

- [ ] **Task C.1 (`L2`):** `*devops sdlc-check`. (*Owner: Tank | Trace: N/A, closeout | Verification: clean-copy `PYTHONNOUSERSITE=1 make setup && make test && make lint`, `bobp make security-scan`, built package contains `sayso.win` and its icons, Linux dependencies unchanged; §10 step 7 (`make run`, which installs) only if the owner asks; verdict in `agents/CHAT.md`*)
- [ ] **Task C.2 (`L2`):** Groom docs, ADR-0018..0020 and lessons. (*Owner: Oracle | Trace: N/A, closeout | Verification: rubric verdicts in `agents/CHAT.md`*)
- [ ] **Task C.3 (`L3`):** `*user test`: offscreen window and documents; [Windows] items listed as unverified; confirms the amended 20.2 and the failure sound for words not typed. (*Owner: Smith | Trace: STORY-SAYSO-19..26 | Verification: verdict and evidence in `agents/CHAT.md`*)
- [ ] **Task C.4 (`L1`):** Retrospective, velocity and backlog (including SEC-007 lockfile and scan). (*Owner: Mouse | Trace: N/A, closeout | Verification: retros in `agents/CHAT.md`, `docs/sprints/RETRO_SPRINT6.md`, `agents/mouse/sprint_log.md`*)
- [ ] **Task C.5 (`L2`):** Launch decision stating what is verified on Windows. No release or PyPI claim of Windows support until the owner's tries pass. (*Owner: Cypher | Trace: STORY-SAYSO-19..26 | Verification: decision in `agents/CHAT.md`*)
- [ ] **Task C.6 (`L1`):** Sprint chat report. (*Owner: Oracle | Trace: N/A, closeout | Verification: `bobp chat-report --moniker SPRINT_6 --summary "..."`*)

---

## Open from Sprint 5 (not Sprint 6 work; full board in `docs/sprints/TASK_SPRINT5.md`)

*   Unchecked there: Tasks 4.5, 5.3 (Switch reviews), 5.1 (Neo), 5.4 (Morpheus code review), C.2 (Oracle; R.2 is checked).
*   Checkboxes lag the record (backlog B56): that board's Owner Gate says 5.4 passed and replacement is **ON** (`field_replace.ENABLED = True`).
*   Owner Gate item 4, the owner's try of replacement, is open. Item 2a (is the acceptance adequately recorded) was left to Switch; see SEC-011 in `agents/switch/accepted-risks.json`.
