# Sprint 6 security review

Consolidated on 2026-12-14 at the owner's request. This is a documentation move, not a new security assessment, scan, gate or risk acceptance. The 12 source reviews below retain their dated scope, findings, verdicts, evidence and limitations; headings and links alone are adapted to this file. Original source filenames are provenance, not live documents.

Append future Sprint 6 design, phase and re-check reviews here as dated sections. Keep individual finding files separate. Windows C1–C3/H1–H8 and Linux H1–H6 belong to their respective design sections; identical labels do not merge those scopes.

Past next actions, GTK fallback/preview obligations, test counts and unverified owner checks describe the state at each sign-off. Later Qt-only direction and reviews supersede earlier implementation plans; consolidation does not turn historical source approval into current native parity. Windows work remains parked. The owner accepted the current UX baseline on December 14; that UX acceptance does not replace the retained security evidence or expand SEC-011 acceptance.

## Contents

- [2026-12-10 — Windows design (parked)](#windows-design)
- [2026-12-10 — Linux parity design](#linux-design)
- [2026-12-10 — Linux Phase 0](#linux-phase-0)
- [2026-12-10 — Linux Phase 1](#linux-phase-1)
- [2026-12-10 — Linux Phase 2a and slice Q](#linux-phase-2a-q)
- [2026-12-10 — Linux Phase 2b](#linux-phase-2b)
- [2026-12-10 — Linux Phase 3](#linux-phase-3)
- [2026-12-11 — Linux Phase 4](#linux-phase-4)
- [2026-12-11 — Linux Phase 5](#linux-phase-5)
- [2026-12-11 — Linux Phase 6](#linux-phase-6)
- [2026-12-11 — Linux Phase 7](#linux-phase-7)
- [2026-12-12 — Neutral presentation seam](#neutral-presentation)
- [2026-12-12 — Production Material state/chat review](#production-material)

<a id="windows-design"></a>

## 2026-12-10 — Windows design (parked)

Provenance: `2026-12-10-sprint6-design.md` (superseded file; original sign-off follows).

### Security Review: Sprint 6 design (SaySo on Windows)

- **Verdict:** No blocking findings
- **Date / reviewer:** 2026-12-10 / Switch
- **Target and version:** `docs/sprints/ARCH_SPRINT6.md` (with ADR-0018 to 0020), `docs/sprints/USER_STORIES_SPRINT6.md` (uncommitted)
- **Assurance level:** L2 - server-supplied text becomes keystrokes in other apps; microphone; password boxes; API key.
- **Findings:** 3 total: Medium 2 (SEC-014, SEC-015), Low 1 (SEC-007, extended)
- **Related work:** SEC-007, SEC-008, SEC-010

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Mouse | Plan the sprint with SEC-014, SEC-015, C1-C3 and H1-H8 as tasks | Now |
| Morpheus | Write SEC-014, SEC-015, C1-C3 into ARCH section 4 and ADR-0020; decide SEC-007 bounds and markers | Before Phase 2 |
| Neo / Trin | H1-H8 with regression tests | In the phase that builds each part |

#### Scope and Threat Model

- **In / out:** the two documents and the current `dictation.py`, `stt_stream.py`, `server_config.py`, `env_file.py`, `text_file.py`, `main.py`, `pyproject.toml`. No Windows code exists; nothing run on Windows.
- **Assets:** dictated words (including passwords), the target apps, microphone audio, the API key.
- **Boundaries:** speech server and network (untrusted words, `http://` allowed), other apps (may be elevated or hung), UI Automation providers, PyPI.
- **Threats:** command injection by typed text, wrong destination, password retention, mic left open, key disclosure, supply chain. Privilege escalation: none added if SaySo never elevates.

#### Confirmation: stories 20.9 and 22.3

Confirmed: words that were never typed stay in Output text unless the box is known to be a password box. Words that were typed are kept only on NOT_PASSWORD (SEC-014 definition) both before and after. Conditions:

- **C1:** the "unless known" rule applies only to words with no keystroke sent; a partly sent word counts as typed.
- **C2:** once any probe in a dictation answered PASSWORD, later words of that dictation that are not typed (SaySo's window, no foreground, elevated, locked) are not kept either.
- **C3:** "known" means a probe answered PASSWORD. An administrator window or the UAC prompt usually cannot be queried, so words spoken at a password box there are readable in Output text until the next dictation or quit. Say this in the guide.

#### Hardening (implementation)

- **H1 Typed text:** remove categories Cc, Cf (except U+200C and U+200D; so all bidirectional controls go), Cs, Co, Cn, Zl, Zp, before both typing and Output text, so Copy then paste cannot carry a newline. One `SendInput` call per word; cap word length (about 256) and the queue.
- **H2 Logs:** the file handler is never DEBUG (`websockets` logs headers, including the key, at DEBUG); delivery and probe errors logged by type only; test that key and words are absent from `sayso.log` and the start-up message box.
- **H3 Settings file:** `QStandardPaths.writableLocation` only; fail on an empty or relative result; never ProgramData; Windows passes no legacy key file to `server_config.load`. The inherited profile ACL satisfies 23.3 (administrators can still read; owner may check with `icacls`).
- **H4 Mic:** check `WTSRegisterSessionNotification` and say so if it fails; also stop on suspend; `capture.kill()` closes the stream synchronously.
- **H5 UI Automation:** `CUIAutomation8` with connection and transaction timeouts; MTA on the worker; no cached or late result is used.
- **H6 Elevation and launch:** any failed check means elevated; never request elevation or `uiAccess`; the shortcut uses `pythonw.exe -P -m sayso.main` so its working folder is not on the import path.
- **H7 Trial:** the sample is typed at most once per activation (a missed second press cannot type forever); same filter as H1; a test shows stdlib only, no socket, no file write.
- **H8 Single instance:** `QLocalServer.UserAccessOption`, a per-user pipe name, bounded read, anything but "show" ignored.

#### Method and Coverage

- **Reviewed by:** manual read of the files above.
- **Tool results:** `make security-scan` (gitleaks only, 297 commits): no leaks; hook and `core.hooksPath` set. `uv pip compile --python-platform windows` plus `uvx pip-audit --require-hashes --disable-pip`: no known vulnerabilities. `accepted-risks.json`: one entry (SEC-011), expires 2027-03-09, not near.
- **Not covered:** all Windows behaviour (UIPI, `GetAsyncKeyState` with an elevated window in front, UI Automation answers per app, pipe ACL). No tests run. Python dependencies are not in `security-scan` (SEC-007).

#### Area Checklist

| Area | What to check | Result |
|---|---|---|
| Input handling and injection | Server words to keystrokes | SEC-015, H1 |
| Authentication and sessions | API key use | Pass: header only, existing core |
| Authorization and access control | No elevation, pipe, hot key | Pass with H6, H8; no hook, only own key |
| Secrets and cryptography | Key at rest and in transit | Pass with H3; `http://` disclosed (23.4) |
| Data protection and privacy | Password words, mic | SEC-014, C1-C3, H4 |
| Error handling and logging | No words or key | H2 |
| Dependencies and supply chain | Three new packages | SEC-007 |
| Configuration, build, and CI | No CI or new target | N/A: none added |
| Files, processes, and network | Settings, log, lock, pipe | H3, H8 |
| Business logic and abuse cases | Focus change, elevated, lock | SEC-015 |

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| SEC-014 | [Probe silence read as not a password](../findings/2026-12-10-win-password-probe-silence.md) | Medium | Open | Morpheus |
| SEC-015 | [Late words follow focus](../findings/2026-12-10-win-late-words-follow-focus.md) | Medium | Open | Morpheus |
| SEC-007 | [Dependencies unlocked and unaudited](../findings/2026-12-05-python-deps-unaudited.md) | Low | Open | Switch / Tank |

#### Root Causes and Recommendations

Windows has no input method, so SaySo must decide where text goes and what is private. Make every uncertain answer fail toward "do not type late" and "do not keep typed words".

#### Sign-off

- **Re-review needed:** Yes, Gate 5a per phase; sooner if a keyboard hook replaces `RegisterHotKey`.
- **Risk acceptance:** None.
- **Verification:** Pending.

<a id="linux-design"></a>

## 2026-12-10 — Linux parity design

Provenance: `2026-12-10-sprint6-parity-design.md` (superseded file; original sign-off follows).

### Security Review: Sprint 6 Linux parity design

- **Verdict:** No blocking findings — design gate only, not implementation acceptance.
- **Date / reviewer:** 2026-12-10 / Switch
- **Target:** `docs/sprints/ARCH_SPRINT6_PARITY.md`, STORY-SAYSO-27, ADR-0021/0022; Smith planning gates approved.
- **Assurance level:** L2 standard: local microphone activation, text injection, secrets and subprocess boundaries change.
- **Findings:** No new findings. Existing Low SEC-007 remains open; accepted High SEC-011 remains visible below.

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Mouse | Include H1–H6 below and Smith carry-forwards in the new Linux task board; park old Windows Phase 2a | Before Neo implementation |
| Tank | Keep dependency bounds and document resolved versions/coverage; existing security-scan does not audit Python dependencies | Phase 0 |
| Neo | Implement H1–H6 at shared boundaries without copying GTK logic | Respective coding phases |
| Trin | Verify rejection, timeout, privacy and stop cases below with synthetic fixtures | Respective phase acceptance |
| Switch | Review changed boundaries and dependency resolution, including SEC-011 re-check | Before each affected phase clears |

#### Scope and Threat Model

In scope: planned local command socket, preview D-Bus bridge, neutral notification/audio services,
process I/O rewrite and preserved password-field handling. Windows code is parked, not re-reviewed.
Assets: microphone consent and audio, dictated/private text, provider keys, focused-field integrity,
configuration integrity and application availability.

Trust boundaries: other local accounts to command socket; same-user desktop clients to D-Bus;
audio backend to bounded capture queue; server/model output to core/UI; configuration files to
settings; model processes to bounded readers; notification text to the desktop notification service.
Third-party runtime packages execute with the user's privileges.

Relevant threats are spoofed mic commands, planted paths/stale locks, command/markup injection,
private text leaking through notifications/logs, unbounded queue/pipe growth and orphaned model or
capture processes. Privilege escalation adds no intended surface: no root, global key hook or new
permission is proposed. Same-user malware is outside this IPC isolation boundary; the existing
D-Bus command surface likewise does not isolate trusted processes within one login.

#### Implementation constraints (gate evidence required)

- **H1 — IPC isolation and framing (Phase 2).** Implement section 5.7's “current user only”
  with an absolute, user-owned private runtime directory and user-restricted socket permissions.
  Reject missing/unsafe runtime locations rather than falling back to a predictable shared `/tmp`
  socket. A lock holder alone may remove its stale endpoint; never follow an untrusted planted
  path or unlink another live owner's endpoint. Exact fixed verbs only, one command per connection,
  bounded bytes/connections and read/response deadlines. Treat an activation token as bounded opaque
  data, never a shell fragment or log payload. Test malformed, oversized, partial, idle and repeated
  commands, unsafe directory/path and stale/live owner cases. No command may bypass controller
  checks for missing key/server, private fields or current talk mode.
- **H2 — Preview ownership (Phase 1/6).** Quit only the known existing GTK owner via its defined
  action, wait with a deadline, refuse if ownership remains, acquire the name without takeover.
  Do not kill unrelated processes, overwrite setup/autostart or retry activation in a loop. Preview
  must restore the input method/shortcut on normal quit and handled signals. Tests use a private
  session bus/fakes; running the real preview needs an owner request because it interrupts GTK.
- **H3 — Data minimization (Phase 1/2/4).** Preserve P6: private words are never retained,
  copied, compared or sent to a model, including queued/late worker results. Notification content
  is status only: exclude dictation, field context, commands, raw exception bodies and API keys.
  Notification failure logs only a safe error type; error text shown to users must be sanitized.
  Use plain text in Qt output unless escaped by the established diff renderer. Test private-field
  transitions and late results through the shared controller, not only an entry adapter.
- **H4 — Capture lifetime (Phase 2).** Bound the raw-audio queue and account for Qt callback
  bursts; a stall or missing device reports failure. Stop/Quit unblocks reads promptly, closes the
  audio source on its owning thread and discards stale samples so restart cannot replay a previous
  dictation. Preserve the existing deliberate 5-second reconnect buffer within an active dictation.
- **H5 — Shared process seam (Phase 3).** Preserve existing argv-based invocation, timeout,
  input/output limits, fresh model-session/privacy rules and no body logging. Bound both queued
  bytes and decoded output; handle a child that floods stderr while stdout is idle, exits without
  newline, blocks on stdin or leaves a descendant holding a pipe. Shutdown must unblock readers,
  terminate the owned process group and reap it. No shell construction or broad process-name kill.
- **H6 — Replacement and settings (Phase 3–6).** Injecting the replacer must preserve SEC-011's
  exact scope, 30-second hold, SEC-012 cursor/selection checks, SEC-013 invalidation-before-delete,
  private-field refusal and recovery text. The existing acceptance does not authorize broader key
  observation or deletion. Preserve safe bounded settings-file I/O and file modes when switching
  paths; do not introduce another config namespace or automatic writes merely by opening Settings.

These make the architecture's existing current-user, bounded-I/O and unchanged-privacy rules
testable. They do not require a new OS adapter or a design rewrite.

#### Method and Coverage

Read the parity architecture, Smith report, current privacy/entry call sites, dependency finding,
accepted-risk record and existing hook/scan configuration. `via` tools were unavailable in this
session, so inspection used `rg` and file reads. No application, microphone, notification, model or
desktop integration was run; no application/manifest/SDLC source changed.

Entry checks: `gitleaks version` = 8.30.1; executable `.githooks/pre-commit` runs
`gitleaks protect --staged --redact`; `git config core.hooksPath` = `.githooks`;
`install-hooks` and git-aware `security-scan-secrets` are present. Existing working hook uses the
compatible `protect` command. No fake key staged and no scan re-run: this is a design review,
not a hook setup or implementation review. Dependency advisory scanning **not run**: no lockfile
or Python audit target exists (SEC-007), and Tank's new dependency draft is not this gate's target.
No claim that newly resolved packages are advisory-free. Implementation and live behavior remain
unverified and require the phase gates and owner's desktop checks.

#### Area Checklist

| Area | Result |
|---|---|
| Input handling and injection | Pass at design level: exact verbs and bounded IPC; H1/H3/H5 |
| Authentication and sessions | Pass at design level: no new credentials; existing model-session rules retained, H5 |
| Authorization and access control | Pass at design level: current-user socket and preview owner checks, H1/H2 |
| Secrets and cryptography | Pass at design level: existing key storage/TLS unchanged; H3 |
| Data protection and privacy | Pass at design level: P6 and unchanged private-field rules; H3/H4/H6 |
| Error handling and logging | Pass at design level: safe status-only failures, H3 |
| Dependencies and supply chain | Existing SEC-007 Low: unlocked/unaudited dependencies; no fresh advisory claim |
| Configuration, build, and CI | Pass at design level: setup excluded from preview; Tank/user mechanism gate retained |
| Files, processes, and network | Pass at design level: private runtime endpoint and bounded process seam, H1/H5/H6 |
| Business logic and abuse cases | Pass at design level: one controller enforces talk/privacy lifecycle, H1–H6 |

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-007](../findings/2026-12-05-python-deps-unaudited.md) | Python dependencies unlocked and unaudited | Low | Open, pre-existing | Switch/Tank |
| SEC-011 | BackSpace replacement cannot confirm the target box | High | Accepted within existing scope until 2027-03-09 | User |

No new findings. Root recommendation: enforce these rules once at shared boundaries and test
them with injected adapters so toolkit migration cannot create divergent safety behavior.

#### Sign-off

- Re-review required at each implementation phase; SEC-011 changes specifically trigger review.
- Existing owner SEC-011 acceptance: 2026-12-09, expires 2027-03-09; warning from 2027-02-23.
  No risk accepted or extended here. No expired or near-expiry acceptance found.
- Verification: design inspection only; implementation, dependency audit and live checks pending.

security gate (design): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-0"></a>

## 2026-12-10 — Linux Phase 0

Provenance: `2026-12-10-sprint6-parity-phase0.md` (superseded file; original sign-off follows).

### Security Review: Sprint 6 Linux parity Phase 0

- **Verdict:** No blocking findings.
- **Date / reviewer:** 2026-12-10 / Switch.
- **Target:** Uncommitted Phase 0 changes to `pyproject.toml`, `Taskfile.yml` and `docs/SDLC.md`; tasks 0.1–0.3.
- **Assurance:** L2 standard, because runtime dependencies and a future live-preview launcher are introduced.
- **Findings:** No new findings; existing Low SEC-007 remains open.
- **Related:** [design review](sprint6.md#linux-design), H1–H6; Trin's UAT-P0-01..04 PASS.

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Review Phase 0 environment readiness | Before Neo Phase 1 |
| Neo | Implement preview ownership/shutdown and privacy checks under H2/H3; declare new packages when created | Phase 1 |
| Switch | Re-review implemented boundaries and preserve SEC-007 visibility | Affected phase gates |

#### Scope and Threat Model

Scope is the Phase 0 dependency declarations, preview target and SDLC update. Existing Windows
trial source and future Qt service implementations are outside this gate. Assets are installed-app
integrity, local settings, microphone consent and future notification/audio privacy. Entry points
are package resolution and an owner-invoked developer preview command. Dependencies execute
with user privileges; setup remains within the project venv. No new OS package, privilege, remote
input, service or credential storage is introduced by this phase.

Supply-chain risk and unintended desktop interruption are the relevant threats. The new preview
target first checks for the still-absent `sayso/ui/preview.py`, then uses existing setup and invokes
that entry; it contains no installed-app restart/install/desktop setup command. H2's bounded
known-owner quit/refusal/name acquisition remains an unimplemented Phase 1 obligation, not a
claimed Phase 0 runtime guarantee. SDLC discloses interruption and shared settings, and retains
owner gates for live preview/install/switch while recording the owner's routine-build delegation.

#### Method and Coverage

Read the manifest/build/SDLC diff, target commands, scratch generated Requires-Dist metadata,
Trin's UAT evidence and the design review. `via` tools are unavailable; used `rg` and file reads.

Entry checks: gitleaks on PATH, executable staged/redacted pre-commit hook, `core.hooksPath` is
`.githooks`, install-hooks and git-aware secrets target present. Existing SEC-011 acceptance is
valid until 2027-03-09; no expiry within 14 days. This phase does not alter its replacement scope.

Ran `bobp make security-scan`: **exit 0**, gitleaks 8.30.1, 303 commits scanned, no leaks found
(2026-12-10 20:58:57, `build/build.out`, also captured in CHAT). Ran `git diff --check`: clean.
No unchanged test suite was repeated. Setup, three focused tests and lint are Tank/Trin evidence,
not Switch execution. No live preview, device, settings or installed app action occurred.

The scan is git-history-aware secrets coverage, **not** an advisory audit or a complete content
scan of every untracked file. Python dependency audit was not run: this repository still has no
lockfile/audit target (SEC-007). No claim of advisory-free or publisher-verified dependencies.

#### Area Checklist

| Area | Result |
|---|---|
| Input handling and injection | Pass for scoped launcher: fixed module invocation; no new remote input parser. H1 belongs to Phase 2b. |
| Authentication and sessions | N/A: no auth/session implementation changed. |
| Authorization and access control | Pass: live preview/install/switch remain owner-invoked; delegation covers routine build approval only. |
| Secrets and cryptography | Pass for diff: no keys or crypto added; required secrets scan clean. |
| Data protection and privacy | Pass for scoped build: dependencies declared but no capture/notification code implemented or invoked; H3/H4 remain future gates. |
| Error handling and logging | Pass: absent-entry guard gives fixed safe diagnostic, before setup/launch. |
| Dependencies and supply chain | Existing Low SEC-007 remains: bounded but unlocked/unaudited packages. |
| Configuration, build, and CI | Pass: Tank approval under recorded owner delegation, existing venv workflow, no new OS dependency or CI permissions. |
| Files, processes, and network | Pass for diff: existing setup process reused, no app/process shutdown command in target; H2/H5/H6 deferred to implementation. |
| Business logic and abuse cases | N/A: no talk/privacy/replacement logic implemented or changed. |

Shared Qt Essentials/Addons, desktop-notifier and platformdirs each have major bounds and are
declared once at runtime; Windows COM remains marked, sounddevice is removed, existing SEC-007
cleanup bounds are preserved. New ui/system/linux package declarations correctly wait until
directories exist. No duplicated service implementation is introduced here.

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-007](../findings/2026-12-05-python-deps-unaudited.md) | Python dependencies unlocked and unaudited | Low | Open, pre-existing | Switch/Tank |

No new root cause or patch needed. Keep dependency coverage limits explicit rather than treating
the successful install or secrets scan as an advisory audit.

#### Sign-off

- Re-review: Phase 1 preview/controller implementation, then service/process phases under H1–H6.
- Risk acceptance: none added, changed or extended; SEC-011 remains valid within its existing scope.
- Verification: required secrets scan and diff hygiene pass; build evidence independently accepted by Trin.

security gate (phase 0): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-1"></a>

## 2026-12-10 — Linux Phase 1

Provenance: `2026-12-10-sprint6-parity-phase1.md` (superseded file; original sign-off follows).

### Security Review: Sprint 6 Linux parity Phase 1

- **Verdict:** No blocking findings for the changed source boundary.
- **Date / reviewer:** 2026-12-10 / Switch.
- **Target:** Shared controller/runtime, Qt ui, Linux preview bridge, GTK adapters, talk-mode preview flag, package list and affected tests; uncommitted tree.
- **Assurance:** L2 standard: command ownership, microphone lifecycle and private-text presentation.
- **Findings:** No new open findings; existing Low SEC-007. Corrected test-isolation incident below has unknown historical impact.
- **Related:** Tasks 1.1–1.3, design H2/H3, `agents/neo/phase1_parity.md`, Trin UAT-P1-01..07.

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Review Phase 1 architecture and DRY boundaries | Before Phase 2a |
| Trin | Preserve fail-closed native-process barrier in controller-flow fixtures and O1 status | Future fixture changes |
| Switch | Review neutral audio/notification boundaries under H3/H4 | Phase 2a gate |

#### Scope and Threat Model

Assets: microphone consent, focused-field integrity, private text/API keys, installed fallback and
desktop input-method/shortcut state. Entry points: owner-invoked Qt preview and temporary Gio
actions, retaining the existing same-login D-Bus trust boundary. Threats considered: takeover,
unintended process activation, retained private text, markup/log injection, late actions after quit
and fixture escape to the real desktop. Later local socket, neutral services and process rewrite
are outside this review; Windows remains parked.

#### Method and Coverage

Read changed/new modules and tests, existing restart helper, Dictation/CleanupMode privacy and
shutdown paths, and Desk's fake-bus construction. No source was executed to open preview,
microphone, models, notifications or input method. No compensation to owner state. `via` tools
unavailable; used file reads and rg.

Entry checks: redacted staged hook enabled via `.githooks`; git-aware scan targets remain.
SEC-011 acceptance valid to 2027-03-09, not within 14 days of expiry; unchanged scope.
Required `bobp make security-scan` **exit 0**, gitleaks 8.30.1, **304 commits, no leaks**
(CHAT 21:17:48, build/build.out). This covers git-history secrets, not dependency advisories or
every untracked file. SEC-007 remains open; no advisory-free claim.

Neo/Trin/Tank validation, not repeated by Switch: affected tests/lint pass; full suite 786 passed,
1 skipped and two locked-display GTK failures, then exact pair passed on private Broadway display
(`/tmp/sayso-gtk-frameclock.9slVqA/gtk-pair.out`). These are separate runs. Trin adds startup/
teardown failure coverage and confirms fixture barrier; real-desktop O1 remains unverified.

#### Boundary Evidence

- **H2:** PreviewBridge reuses fixed-app-ID bounded stop_running, whose quit uses NO_AUTO_START
  and no process kill. Registration refuses a remote/racing owner, without replacement flags.
  Dispatcher rejection precedes bridge/runtime startup. Exceptions release bridge and successfully
  created runtime even if window construction fails. Signals/window/app Quit share teardown.
- No install/setup/autostart rewrite in the bridge. Preview's manage_autostart=False suppresses
  login-file changes. Existing temporary hold-key ownership/restoration and deliberate shared
  hold-preference saves remain. Real adapters run only with an explicitly invoked preview.
- **H3:** Both shells use the same Dictation/CleanupMode path: no copied word handler or private
  bypass. Flow tests cover private words typed without transcript/model retention and late model
  answers after shutdown. Qt output uses setPlainText; banner explicitly PlainText; Copy reads
  the retained shared transcript. Bridge receives status strings, not dictation. New shutdown/
  startup logs omit exception payloads. Existing server/config error paths remain shared.
- Controller shuts once and rejects future toggle/refresh. Independent resource shutdown continues
  after one fails. Qt stops its timer, closes sound/bridge, restores signal handlers through finally
  blocks. Existing CleanupMode cancels/drains late results and clears text. Fresh-interpreter guards
  keep Gtk/Gdk/Adw out of the Qt dependency path; environment preparation avoids direct IBus client use.
- Actual ui/linux packages are declared. No dependency beyond Phase 0. Focused-test routing removes
  unconditional tests/ argument while configured pytest testpaths preserves default discovery.

#### Corrected Test-Isolation Incident

Two earlier controller-flow tests used a synthetic entry whose real close() could launch
`sayso.ibus_restore xkb:us::eng`, attempting a real input-method change. Historical execution/
success and actual desktop impact are **unknown**; no surviving helper does not prove no impact.
No compensating input-method operation was made.

Final controller-flow fixtures install an autouse fail-closed replacement for
sayso.ibus_engine.subprocess.Popen before tests, plus an explicit mock around intentional
shutdown. The helper cannot launch even if an earlier assertion fails. Desk injects a MagicMock
IBus bus, synthetic field/capture stream and model job queue. Qt tests inject runtime/bridge fakes;
bridge tests inject the Gio application and patch owner shutdown; import subprocesses only import.
No new inspected test path invokes real runtime composition, preview main, portal binding or
mic/model startup. Trin independently verified corrected tests. This does not assert global
sandboxing of all historical tests. Root cause: a real resource finalizer used in a synthetic
fixture; preserve the new process barrier.

#### Area Checklist

| Area | Result |
|---|---|
| Input/injection | Pass: fixed Gio actions, typed hold state, plain output/banner. |
| Authentication/sessions | N/A: credential/model session protocols unchanged. |
| Authorization | Pass: fixed known owner, no takeover/kill; live preview remains owner action. |
| Secrets/crypto | Pass for changed boundary: safe new diagnostics, no new key handling, scan clean. |
| Privacy | Pass synthetically through shared private/late-result refusal; actual O1 pending. |
| Errors/logs | Pass: payload-free new shutdown/startup errors; independent cleanup continues. |
| Dependencies | Existing SEC-007: no lockfile/advisory gate. |
| Build/config | Pass: package declarations/targeted discovery; installed setup unchanged. |
| Files/process/network | Pass for new boundary: no shell or remote endpoint; fixture correction above. |
| Business logic | Pass: hold toggle stops only; shared controller, idempotent close. |

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-007](../findings/2026-12-05-python-deps-unaudited.md) | Unlocked/unaudited dependencies | Low | Open, pre-existing | Switch/Tank |
| SEC-011 | BackSpace cannot confirm the target box | High | Existing acceptance expires 2027-03-09; unchanged scope | User |

#### Sign-off

Re-review later boundaries and fixture/native-finalizer changes. No risk acceptance added or
extended. Synthetic evidence clears this source gate; actual desktop parity and unknown earlier
input-method impact remain explicit limitations.

security gate (phase 1): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-2a-q"></a>

## 2026-12-10 — Linux Phase 2a and slice Q

Provenance: `2026-12-10-sprint6-parity-phase2a-q.md` (superseded file; original sign-off follows).

### Security Review: Phase 2a and Qt-only slice Q

- **Verdict:** No blocking findings for the final source snapshot.
- **Date / reviewer:** 2026-12-10 / Switch.
- **Target:** Neutral audio/sounds/notifications, toolkit-free buffers/queues/status text, runtime/Qt lifecycle, read-only startup guard, Qt-only retirement and manifest/build changes. Includes notifier `_deliver` extraction after QA.
- **Assurance:** L2 standard: microphone data and desktop notification privacy/lifetimes.
- **Findings:** No new findings; existing Low SEC-007 stays open. No risk accepted here.
- **Related:** H3/H4, amended task/architecture, Neo `phase2a_qt_cutover.md`, Trin UAT-P2A-01..04/Q-01..02 and `gtk_retirement_mapping.md`.

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Review final shared-service and Qt-only boundaries, including deferred-control ledger | Before Phase 2b |
| Neo | Preserve H3/H4 while wiring later UI; implement H1 instance/verbs separately | Next authorized slices |
| Trin | Keep O1/O2 and missing settings/compare/recovery/meter claims open until evidenced | Later acceptance |
| Switch | Review H1/H3/H6 instance/paths boundary | Phase 2b gate |

#### Scope and Threat Model

Owner's explicit Qt-only/no-fallback direction supersedes prior GTK adoption/retirement gates.
No requirement to restore GTK or maintain a compatibility shell applies. This review covers
current source only; installed app, actual devices, desktop services and model providers were
not exercised or changed by Switch. Later process/instance rewrites and full UI are excluded.

Assets: raw audio, private text/API keys, input-method state, clipboard integrity, desktop
notification privacy and shutdown availability. Boundaries: Qt device callbacks to stream worker,
status requests to private asyncio worker/backend, local owner query and Qt lifecycle to native
adapters. Threats: unbounded sample/pending growth, stale replay, cross-thread hardware access,
private body/log disclosure, stale notice races and unintended installed-owner shutdown.

#### Method and Coverage

Read actual service/buffer/queue/status/runtime/Qt/startup code, capture injection diff, fake
service and controller-flow fixtures, notification races/timeouts, retirement mapping and UAT.
Also read the installed desktop-notifier send contract: backend exceptions may be swallowed,
so the wrapper's dispatched callback check is relevant. `via` unavailable; used rg/file reads.

Entry checks: gitleaks installed, staged/redacted executable hook enabled through `.githooks`,
git-aware scan targets present. Existing SEC-011 acceptance valid to 2027-03-09, not near expiry;
scope unchanged. Required `bobp make security-scan` **exit 0**, gitleaks 8.30.1,
**304 commits, no leaks** (CHAT 21:55:50, build/build.out). `git diff --check` clean.
No unchanged tests repeated by Switch. Scan is git-history secrets coverage, not complete
untracked-content or dependency-advisory coverage. No advisory-free claim; SEC-007 remains.

Retained evidence: full pre-final-small-changes 752 passed/1 skipped, 93%; later changed-error
15 pass, QA PCM alignment fix and expanded audio/notice suite 18 pass, then final notifier-only
7 pass after `_work`/`_deliver` extraction; lint/diff pass. These are separate runs, not a new
invented full-suite total. Actual hardware, notification display/replacement/cancellation and
permission behavior remain O2. No live service/device/input/model/source-app action performed.

#### Security Evidence

**H4 capture:** CaptureBuffer caps pending data at 30,720 bytes (640 ms), rounds overflow discard
to whole PCM16 samples across old+incoming chunks, retains a trailing partial sample until another
byte arrives, and never returns odd sample lengths. Source drain bounds allocations and callbacks.
Two-second stall and explicit close discard queued samples; condition notification unblocks reads.
QAudioSource creation/reopen/native stop remain on Qt owner thread; worker kill first closes the
buffer then signals owner-thread stop. Default-device signal plus two-second poll reopens active
capture and clears old pending bytes; absent/unsupported devices close rather than fallback.
Existing five-second active-dictation reconnect buffering stays in StreamingSTT. No capture CLI
or subprocess remains in production; synthetic transport tests inject their adapter.

**Sounds:** Four fixed cues, coalesced current/pending requests and at most four queued cues;
Qt signal marshals worker requests, watchdog/end/error advance playback, missing player/path
is quiet, close drops pending cues and stops playback. No diagnostic bodies or external player.

**H3 notices:** Four fixed kinds bound pending work. Arbitrary incoming messages are converted
to fixed safe status text before queuing; dedup/once stores bounded hashes, not raw messages.
Backend sends title/body/status only. Dependency notification logging does not propagate;
wrapper errors log exception type only. Clear-old precedes send-new, stale generation checks
run before/after dispatch, withdrawal clears a late dispatch, and a failed clear does not send
a second known-visible notice. Send/clear use two-second wait_for deadlines; close wakes the
worker and uses a bounded join; final quit warning is fixed safe text. `_deliver` extraction
retains generation/order/timeout behavior. This is deliberate serialized replacement with a
brief gap, not atomic replacement. Native backends must still be checked under O2; cancellation
cannot prove remote notification removal if a platform service has already acted.

**Lifecycle/Q:** Main routes to one Qt application, with no Gio.Application/actions bridge,
automatic old-owner shutdown or GTK/Pulse production path. Startup queries NameHasOwner using
NO_AUTO_START/1000 ms and refuses a conflicting owner before runtime construction. This read-only
query does not implement race-free single-instance ownership: Phase 2b remains required. Runtime
close independently releases dictation/hotkey, sounds, audio and notifier; Qt timer/clipboard
callback guards reject late updates. Shared private-field/late-result logic remains retained.
Build source launch no longer installs or stops the installed app. Native IBus remains an OS
adapter; setup and actual installed migration remain explicit later actions.

**Retirement/testing:** GTK-only widget/lifecycle tests were retired with deleted source; core
rules/notice/command/composition/native/privacy/replacement contracts retained or rehomed as
recorded by Trin. Full settings/diff/compare/recovery/meter/theme/accessibility remain pending,
not passed by deleting tests. Current new fixtures use injected device/player/notifier/bus/runtime
fakes; controller-flow native Popen barrier and shutdown mock remain. Earlier possible real IBus
restore impact is still **unknown**; no compensating input-method action or “untouched” claim.

#### Area Checklist

| Area | Result |
|---|---|
| Input/injection | Pass: fixed notice kinds/safe bodies, bounded PCM; no shell capture path. |
| Authentication/sessions | N/A: provider credential/session protocols unchanged; actual notification consent untested. |
| Authorization/access | Pass for scoped change: read-only old-owner refusal, no takeover/shutdown/compatibility bridge. |
| Secrets/crypto | Pass: no new key storage/crypto, fixed safe notification bodies, required scan clean. |
| Privacy | Pass synthetically: bounded/discarded audio, no raw body queue/logs, shared private-field path. |
| Error/logging | Pass: type-only notifier errors, silent playback failures; hardware failures close capture. |
| Dependencies | Existing SEC-007 Low/open; bounded but unlocked/unaudited packages. |
| Build/config | Pass within owner Qt-only direction: Qt packages/classifier, reduced OS prerequisites, source-only launch. |
| Files/process/network | Pass for scoped services: trusted sound-file data, no new remote endpoint or subprocess capture. |
| Business logic | Pass synthetically: generation/withdraw sequencing, safe close, no stale capture restart. |

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-007](../findings/2026-12-05-python-deps-unaudited.md) | Python dependencies unlocked and unaudited | Low | Open, pre-existing | Switch/Tank |
| SEC-011 | BackSpace cannot confirm target box | High | Existing acceptance to 2027-03-09, scope unchanged | User |

No new application finding or patch requested. Keep native boundaries injectable and make the
remaining instance/UI/desktop gaps explicit rather than treating synthetic service success as parity.

#### Sign-off

Re-review later H1/H5/H6 boundaries and any changed privacy/native-fixture behavior. No risk
acceptance added/extended. Prior GTK-fallback obligations are superseded by the owner.

security gate (phase 2a): No blocking findings

security gate (slice Q): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-2b"></a>

## 2026-12-10 — Linux Phase 2b

Provenance: `2026-12-10-sprint6-parity-phase2b.md` (superseded file; original sign-off follows).

### Security Review: Phase 2b paths, instance and commands

- **Verdict:** No blocking findings for the final source snapshot.
- **Date / reviewer:** 2026-12-10 / Switch.
- **Target:** `system/paths.py`, `system/instance.py`, launch/activation, command protocol/CLI, main/Qt composition and path-consumer changes; final basename fix included.
- **Assurance:** L2 standard: local commands can activate microphone and modify talk mode.
- **Findings:** No new findings; existing Low SEC-007 remains open.
- **Related:** H1/H3/H6; Neo `phase2b_commands.md`, Trin UAT-P2B-01..06.

#### Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Review Phase 2b single-channel/shared-path architecture | Before next phase |
| Neo | Preserve bounded one-shot command handling and private endpoint ownership | Later integration |
| Switch | Review shared subprocess/cleanup seams under H5/H6 | Phase 3 gate |

#### Scope and Threat Model

Assets: mic consent, focused-field integrity, private configuration, activation token and app
availability. Entry points: exact local JSON-line command, environment-selected runtime/config
locations, local CLI and window activation. Trust boundary is other local accounts versus a
user-owned private endpoint; same-user malware is outside this boundary, as with desktop D-Bus.
Threats considered: planted resources/path traversal, stale-owner takeover, malformed/oversized
frames, idle clients/resource exhaustion, duplicate toggle delivery, token/diagnostic leakage
and bypassing core mic guards. No remote endpoint, shell protocol, new privilege or GTK fallback.
Later subprocess/UI/installed-upgrade behavior and live desktop focus are outside this gate.

#### Method and Coverage

Read actual path/protocol/server/client/CLI/launch/activation/Qt code, path consumers and affected
temporary-endpoint/CLI/core fixtures; reviewed Neo and Trin evidence. `via` unavailable; rg/file
reads used. No live app/service/device/config/input/model/install action performed by Switch.

Entry checks: executable staged redacted hook remains enabled via `.githooks`; existing git-aware
secrets target available. SEC-011 acceptance remains valid to 2027-03-09, no approaching expiry;
no scope or acceptance change. Ran `bobp make security-scan-secrets`: **exit 0**, gitleaks 8.30.1,
**304 commits, no leaks** (CHAT 22:19:53, build/build.out). `git diff --check` clean. This is
git-history secrets coverage, not an advisory audit or blanket untracked-file coverage. Existing
SEC-007 remains Low/open; no new dependency-audit claim or target introduced.

No unchanged suite repeated. Retained validation: Neo full 808 passed/1 skipped, 92%; subsequent
validation-before-owner-lookup fix 38 affected pass; QA malformed-response/expiry/privacy and
basename red→fix batch 54 pass, final lint/diff pass. Different runs remain distinct. Native
window focus, real speech/desktop services and full Qt UI are still pending owner/later checks.

#### Boundary Evidence

**H1 private resources:** Linux requires explicit absolute XDG runtime base, owned by this uid
without group/other permission. Canonical-path equality rejects symlinked locations. Only server
creation creates the private SaySo child; ordinary lookups do not create it and never fall back
to shared `/tmp`. Endpoint/lock validation uses lstat, expected type, ownership/mode and single
link count. Planted symlinks/regular endpoints are refused rather than unlinked. QLockFile stale
time0 relies on dead-process checks, never forced live-lock removal. Only acquired lock holder
may remove a validated dead socket, after bounded failed live probe and revalidation. UserAccess
socket plus private directory and chmod0600 isolate other accounts. Same-user races/malware are
not claimed isolated.

**H1 framing/lifetime:** Exact version1 dict and verb allowlist; duplicate/unknown keys, wrong
types, duplicate lines, invalid UTF-8/JSON and recursion errors refuse. Max2048-byte frame,
show-only opaque max1024-byte UTF-8 token without NUL; encode validates before absent-owner
lookup/startup. Server buffers capped to frame+1 and at most8 retained clients, fixed500ms
read/reply drain deadline. A connection dispatches at most once. Server callback failure returns
fixed refusal without request/token/exception logging. Client reply <=16 bytes and only exact
ok/refused, connect/write/reply share one deadline; malformed/oversized/partial replies fail.

**Launch/races:** CLI parse/help precede GUI/config migration. Existing owner accepts one command;
no-owner quit never launches. Explicit start uses fixed argv with DEVNULL streams and a new session,
not shell or token arguments. Startup retries only no-owner results before possible delivery;
timeouts/ambiguous delivery are not retried, preventing duplicate toggle. Contender forwards to
lock winner with bounded wait. Child failure/refusal/timeout emit fixed safe CLI diagnostics.
ACK is command acceptance, never confirmed mic-on. Neutral lock is acquired before the existing
read-only old-installed-owner query; source never activates/stops an old app or exports old actions.

**H3 core/token:** AppSession commands reject closed state. Toggle enters the shared controller:
hold mode can stop only, Dictation checks missing config before activating input/capture; private
handling stays in the existing word/cleanup path. Show token is scoped environment data around Qt
activation and restored in finally, never shell/log/argv content. Fixed command responses include
no private text, token or detailed errors. Qt teardown closes server clients/endpoint/lock in finally.

**H6 paths:** platformdirs preserves existing SaySo Linux namespace and XDG override, rejects
relative config roots and invalid basename names including empty/dot/dotdot. Consumers import one
policy. Config lookup creates no directories/files; existing credential formats/private writers
remain unchanged. One-time former-name migration runs on actual app startup/explicit setup, not
ordinary help/command-only lookup. No new config namespace, read-triggered save or GTK compatibility.

**Fixtures:** Channel integration uses private TemporaryDirectory endpoints and isolated client/
responder/dead-lock child processes, not production runtime directories; CLI launch/core resources,
owner query and activation calls are mocked. Existing controller-flow fail-closed Popen barrier
remains; earlier possible IBus helper impact is unknown and no compensation was made. These are
bounded inspected fixtures, not a claim of global native-call sandboxing across all historical tests.

#### Area Checklist

| Area | Result |
|---|---|
| Input/injection | Pass: exact bounded JSON-line/types/verbs, opaque token, fixed argv. |
| Authentication/sessions | Pass for local scope: uid-private resources; no new credential/session protocol. |
| Authorization/access | Pass: user-only socket/directory, lock-owner cleanup, controller guards. |
| Secrets/crypto | Pass: no new key storage/crypto; safe responses/logs, required scan clean. |
| Privacy | Pass synthetically: no token/text return or diagnostics; shared private-field path retained. |
| Errors/logging | Pass: fixed safe errors; uncertain delivery not retried. |
| Dependencies | Existing SEC-007 Low/open; no advisory claim. |
| Build/config | Pass for scoped paths: no read writes, preserved formats/namespace. |
| Files/process/network | Pass: lstat/type/mode/link checks, private socket, bounded fixed-argv launch. |
| Business logic | Pass: at most one dispatch/connection, bounded races, ACK is not mic state. |

#### Findings

| ID | Title | Severity | Status | Owner |
|---|---|---|---|---|
| [SEC-007](../findings/2026-12-05-python-deps-unaudited.md) | Python dependencies unlocked and unaudited | Low | Open, pre-existing | Switch/Tank |
| SEC-011 | BackSpace cannot confirm target box | High | Existing acceptance to 2027-03-09; unchanged | User |

No new root cause or patch requested. Preserve one path/channel policy rather than adding OS-
specific parsing/command rules. Native Windows/macOS security behavior is not established here.

#### Sign-off

Re-review future IPC/privacy/native-fixture changes and Phase3 H5/H6 seams. No risk accepted or
extended. Desktop checks, complete screens and installed delivery remain pending.

security gate (phase 2b): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-3"></a>

## 2026-12-10 — Linux Phase 3

Provenance: `2026-12-10-sprint6-parity-phase3.md` (superseded file; original sign-off follows).

### Security Review: Phase 3 shared process and cleanup seams

- **Verdict:** No blocking findings. **Date/reviewer:** 2026-12-10 / Switch.
- **Target:** procio and ACP/Claude/Agy/Codex adapters; injected replacement/retention and extracted fix preparation. **Assurance:** L2, subprocess and deletion boundaries.
- **Findings:** No new findings. Existing SEC-007 Low/open; SEC-011 accepted until 2027-03-09, scope unchanged and not near expiry.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Review Phase 3 shared boundaries | Before Phase 4 |
| Neo | Keep existing safety behavior while completing Qt controls | Phase 4 |

#### Scope, Method and Evidence

Reviewed final source diff, procio, Linux replacer, retention result, fix preparation and relevant
synthetic-child/fake-field fixtures. Assets: private text, focused-field integrity and process
availability. Boundaries: provider pipes and injected native replacement. Threats: pipe floods,
blocked input/descendant pipes, orphaned children, body diagnostics and changed deletion/privacy
sequencing. Windows native process-tree behavior and live models/desktop are excluded.

H5: queues cap bytes/chunks, input/output accumulation caps are enforced, independent pipe workers
avoid stdin/stdout/stderr deadlock, RPC requires newline while one-shot permits EOF. Deadlines and
errors contain no argv/body. Shared termination targets owned new-session POSIX groups and reaps
with a deadline; close wakes waiting readers and joins workers. All production adapter spawns still
use argv, new sessions and existing fresh-session/tool-denial rules; no shell or model-body logging
added. Three kill implementations and two select loops are replaced by the one seam.

H6: CleanupMode retains words only after explicit Boolean keep permission and private checks;
Linux replacer injected once, default is copy-only. Source lookup precedes the fix privacy callback.
Moved native code retains SEC-011's 30-second hold/scope, SEC-012 cursor/selection/focus checks,
private/unsafe-character refusal and SEC-013 memory invalidation before BackSpace. No broader key
observation or deletion authorized. Existing late-result refusal remains.

No unchanged tests repeated. QA evidence: full828 passed/1 skipped/17 subtests, affected215 cleanup,
54 adapter checks plus14 Codex/procio checks; six synthetic-child tests exercise actual flood/cap/
blocked-stdin/descendant-held-pipe/reap/reader-wake behavior. Updated mocks assert transport-close
ownership rather than obsolete inline kill implementation; actual group tests remain. QA's newly
guarded field-replacement shutdown cases4 pass and lint pass. New module autouse Popen mock blocks
the overlooked synthetic-entry restoration helper path; controller fail-closed barrier retained.
Earlier runs may have attempted real IBus restore; impact remains unknown, no compensation.

Hook still enabled via `.githooks`; accepted-risk record inspected. Required
`bobp make security-scan-secrets`: **exit0, gitleaks8.30.1,304 commits,no leaks** (CHAT22:40:45,
build/build.out). Diff check clean. This is git-history secret coverage, not a dependency audit
or complete untracked-content scan. No advisory-free claim. No live model/device/app/config/input/
install action performed. `via` unavailable; inspection used file reads/rg.

#### Area Checklist

| Area | Result |
|---|---|
| Input/injection | Pass: bounded pipes, fixed argv, sanitized protocol failures. |
| Authentication/sessions | Pass: existing fresh-session/tool restrictions retained. |
| Authorization | Pass: owned process groups; replacement scope unchanged. |
| Secrets/crypto | Pass for diff: no new credentials/crypto; scan clean. |
| Privacy/logging | Pass: explicit keep/private guards, no body diagnostics. |
| Dependencies/build | Existing SEC-007 coverage gap; no new mechanism in this slice. |
| Files/process/network | Pass synthetically: bounded I/O/shutdown, no new network/file grant. |
| Business logic | Pass: SEC-011/012/013 and late-result sequencing retained. |

#### Findings and Sign-off

| ID | Severity/status | Owner |
|---|---|---|
| SEC-007 | Low/open, pre-existing unlocked/unaudited dependencies | Switch/Tank |
| SEC-011 | High/existing acceptance to2027-03-09, unchanged scope | User |

No new root cause or patch requested; no risk accepted/extended. Re-review affected native/privacy
boundaries when changed. Full Qt screens and owner desktop/model checks remain pending.

security gate (phase 3): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-4"></a>

## 2026-12-11 — Linux Phase 4

Provenance: `2026-12-11-sprint6-parity-phase4.md` (superseded file; original sign-off follows).

### Security Review: Phase 4 Qt main window

- **Verdict:** No blocking findings. **Reviewer/date:** Switch, 2026-12-11.
- **Target:** Qt cleanup/comparison/diff controls, AppSession bindings and transcript presentation. **Assurance:** L2, private text and clipboard boundaries.
- **Findings:** No new findings; existing SEC-007 Low/open. SEC-011 acceptance valid to 2027-03-09, unchanged scope.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Review Phase 4 actual shared controls and DRY wiring | Before Phase 5 |
| Neo | Complete Settings/meter/accessibility without changing core privacy/replacement scope | Phase 5 |

#### Scope and Evidence

Read new Qt panels/DiffText/window/AppSession, shared cleanup presentation, core choice/privacy
paths and real-core UI tests. Assets: private dictation/context, clipboard and focused-field
integrity. Boundaries: model output to widgets/copy, user choice to existing core, late worker
results to current session. Threats: interpreted model markup, private/stale data disclosure,
choice causing external-field rewrite or wider provider/context sharing. Native replacement and
provider adapters remain the previously reviewed implementation; no new execution boundary.

H3: output is read-only plain text; diff uses QTextCursor.insertText with formatting, never HTML.
Comparison summaries and cleanup/error labels explicitly use PlainText. Copies use retained core
result/recovery strings and cleaned diff text. New private passage clears old result boxes; existing
core private/session-generation guards reject late primary/comparison answers. Tests demonstrate
no secret in output, clipboard, models or late boxes. Rendering blocks preference signals so polling
does not launch providers or persist choices; actual user controls call existing core APIs once.
Model/context/trigger decisions remain in core, with no widget field-context access or new provider.

H6: click/Return choice and copy are clipboard/core-memory operations, not entry replacement.
Dragging/selection does not choose; late primary results preserve an explicit choice. Model changes
retain current-session snapshot behavior. Fix/manual-recovery labels and values use the shared
mode/status data. Native deletion/hold/cursor/selection/private/invalidation guards are unchanged.
Closed AppSession rejects callbacks/late automatic clipboard writes. No broader SEC-011 acceptance.

Evidence retained without broad rerun: real-core/offscreen UI24 pass; integration850 pass/1 skip
and two obsolete glyph assertions subsequently corrected with66 affected passes, lint pass;
Trin absorbed/deleted standalone smoke, updated retirement mapping and verified24 UI tests plus
lint. These are distinct runs. Fixtures assert offscreen and refuse native Popen; fake fields/models
and temporary preferences isolate actual desktop/config/provider resources. Earlier possible IBus
helper impact remains unknown, no compensation. O4 real replacement/unfocused Wayland clipboard,
Settings/meter/theme/accessibility remain pending; source success does not establish full parity.

Hook/acceptance checked: `.githooks` enabled; SEC-011 not near expiry. Required existing
`bobp make security-scan-secrets` **exit0, gitleaks8.30.1,305 commits,no leaks** (CHAT11:08:24,
build/build.out); diff check clean. Git-history secrets scan is not an advisory audit or complete
untracked-content scan; SEC-007 remains open. No live app/provider/device/config/input/install action
or unchanged test rerun. `via` unavailable; rg/file reads used.

#### Checklist and Findings

| Area | Result |
|---|---|
| Input/rendering | Pass: literal output/diff and plain dynamic summaries/errors. |
| Auth/provider sessions | Unchanged; existing core owns provider/context rules. |
| Authorization/business logic | Pass: explicit user choices only; no widget field rewrite. |
| Privacy/clipboard | Pass synthetically: retained data, private/late-result guards and closed callback refusal. |
| Errors/secrets/logs | Pass for diff: no new body logging/key handling; scan clean. |
| Dependencies/build/process/network | No new packages or execution surface; existing SEC-007 Low/open. |
| Files/config | Existing preference writers reused; tests use temporary files. |

| ID | Severity/status | Owner |
|---|---|---|
| SEC-007 | Low/open, pre-existing unlocked/unaudited dependencies | Switch/Tank |
| SEC-011 | High/existing acceptance to2027-03-09; unchanged | User |

No patch requested or risk accepted/extended. Re-review later settings/private-data wiring changes.

security gate (phase 4): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-5"></a>

## 2026-12-11 — Linux Phase 5

Provenance: `2026-12-11-sprint6-parity-phase5.md` (superseded file; original sign-off follows).

### Security Review: Phase 5 Settings and meter

- **Verdict:** No blocking findings. **Reviewer/date:** Switch, 2026-12-11.
- **Target:** SettingsDraft/Qt dialog, meter/theme/accessibility bindings and spike retirement.
- **Assurance:** L2, settings/key write boundary. **Findings:** No new findings; SEC-007 Low/open.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Review Phase 5 DRY/settings boundaries | Before desktop Phase 6 |
| Neo | Preserve existing private settings formats and explicit installed-action boundary | Phase 6 |

#### Focused Review

Assets are server credentials, settings integrity and clipboard privacy. Boundaries are edited
form values to existing file writers and config diagnostics to the dialog. Threats: partial
validation causing unrelated writes, legacy-key copying, accidental Save/Restore, secret echo
and changes to file/path semantics. Native device/desktop acceptance is excluded.

H6: draft snapshots existing APIs without writes; only changed values are passed to writers.
Edited locked groups refuse before unrelated writes. Changed targets are read/preflighted and
every edited value validated before the write loop. Existing formats/config path policy and
mkstemp+replace private-mode0600 writer remain. No multi-file atomicity claim: later filesystem
failure can leave earlier successfully written files changed. Unchanged Save does not create
files or copy a legacy key. Explicit rules Restore changes the draft and writes/removes the
override only on Save; Cancel/Escape/close discard. Non-Save buttons cannot become Enter default.

Key uses password echo by default with deliberate reveal; no automatic key clipboard operation
or logger added. Validation messages do not echo entered key/model content; config errors identify
file/type, not bytes, and Qt status uses PlainText. OSError display is type-only. UI performs no
provider/network operation. Meter/theme add no credential/process boundary; prototype styling
was absorbed once and old assets removed, no new dependency.

Read settings/dialog, existing env/text/server writers, relevant tests and QA report. Retained
evidence without rerun: full871 pass/1 skip/17 subtests; later80ms cadence fix21 affected passes,
locked-group edited-save4 passes and final lint11:23:50. Temporary files/offscreen Qt and existing
native barriers isolate fixtures. O4/O5 real clipboard/theme/scaling/screen-reader remain pending.
Earlier possible helper impact remains unknown; no compensation. No live app/device/model/config/
input/install action or new screenshot performed by Switch. `via` unavailable; rg/file reads used.

Hook enabled via `.githooks`; SEC-011 acceptance valid until2027-03-09, unchanged and not near
expiry. Existing `bobp make security-scan-secrets` **exit0, gitleaks8.30.1,305 commits,no leaks**
(CHAT11:25:33, build/build.out); diff check clean. Git-history secrets scan is not dependency
advisory/untracked-content coverage; no advisory-free claim.

#### Checklist and Findings

| Area | Result |
|---|---|
| Input/files/config | Pass: whole-edit validation/preflight, only-changes, preserved private writer. |
| Secrets/privacy/logging | Pass: hidden key, deliberate reveal, no key copy/body diagnostic. |
| Authorization/business logic | Pass: explicit Save, locked refusal, Cancel/Restore semantics. |
| Auth/session/network/process | Unchanged; new form/meter makes no production network/provider call. |
| Dependencies/build | No new packages; existing SEC-007 Low/open. |

| ID | Severity/status | Owner |
|---|---|---|
| SEC-007 | Low/open, existing unlocked/unaudited dependencies | Switch/Tank |
| SEC-011 | High/accepted to2027-03-09, unchanged replacement scope | User |

No patch requested or risk accepted/extended. Re-review desktop setup/upgrade in Phase6.

security gate (phase 5): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-6"></a>

## 2026-12-11 — Linux Phase 6

Provenance: `2026-12-11-sprint6-parity-phase6.md` (superseded file; original sign-off follows).

### Security Review: Phase 6 desktop delivery source

- **Verdict:** No blocking findings. **Reviewer/date:** Switch, 2026-12-11.
- **Target:** Linux setup/shortcut/autostart, read-only owner check, shared installed-entry launch and package/build delta. **Assurance:** L2, desktop command/file writes.
- **Findings:** No new findings. Existing SEC-007 Low/open; SEC-011 accepted to2027-03-09, unchanged scope.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Review final desktop source/package boundaries | Before Phase7 cleanup audit |
| Neo | Finish remaining native-module/trial retirement without compatibility copies | Phase7 |

#### Focused Review

Assets: credential/config integrity, installed command identity and owner desktop state. Entry
points: explicit setup, executable path and current instance resources. Threats: writes while
owner is running/uncertain, executable command injection, excessive deletion, unintended login
changes or legacy activation. Actual installation/login/desktop behavior is excluded.

H1: default setup checks validated private Qt lock/socket before the old read-only bus guard,
before config migration/files/gsettings. Any existing lock refuses, including possibly stale;
socket-only probe is bounded100ms, sends no command and never removes/repairs resources. Unsafe
or indeterminate checks fail closed. Old-owner NameHasOwner is bounded1s/NO_AUTO_START, with no
shutdown/takeover. This is a preflight check, not a transaction locking out every concurrent
future startup. User explicitly invokes setup; normal source launch neither installs nor runs it.

H6: fixed desktop/SVG targets, named old service and three former-name assets bound deletion;
other app/config files are not swept. Former-name copy preserves modes through private staging
and leaves existing SaySo settings untouched. Desktop Exec rejects controls/CR/tab/NUL, quotes,
backslash/dollar/backtick/percent/newline and quotes accepted spaced/metacharacter paths. Fixed
toggle/background argv contains no shell. Shortcut conflict removal remains explicit and prints
the affected binding. Saved hold controls login file/toggle binding, repeatable in fixtures.

Shared installed_entry validates console basename/file/executable and preserves pipx's stable
symlink; installed background children retain that identity. Genuine source uses Python module
argv and receives no installed-login callback. Runtime callbacks preserve existing hold/portal
rules. No D-Bus activation service/action bridge or GTK fallback is shipped. Settings/key formats
and private writer behavior are unchanged; no new body/credential log added by this slice.

Read final setup/shortcut/launch/runtime/owner code, migration deletion bounds and QA/package
evidence. Retained validation without broad rerun: earlier full888 pass/1 skip; two QA red cases
fixed, final48 affected pass/lint11:41:45. Tank/Trin final scratch wheel:135100bytes,86entries,
all78 source modules byte-match, no service/GTK/bridge/spikes/tests. Tests use private HOME/XDG,
fake gsettings/bus/spawn; no real owner resources. Actual upgrade/login O6 and Phase7 audit pending.

Existing hook enabled via `.githooks`; acceptance expiry valid/not near. Required existing
`bobp make security-scan` **exit0**, gitleaks8.30.1,305commits/no leaks (CHAT11:44:44).
Diff check clean. These are git-history secrets checks, not dependency
advisory or exhaustive untracked-content coverage; no advisory-free claim. No live setup/install/
app/device/model/config/input action, new screenshot or broad test rerun by Switch. Earlier possible
IBus helper impact remains unknown, no compensation. `via` unavailable; rg/file reads used.

#### Checklist and Findings

| Area | Result |
|---|---|
| Input/commands | Pass: validated quoted executable text, fixed argv, no shell. |
| Auth/authorization/lifecycle | Pass: conservative read-only owner refusal before mutation, no takeover. |
| Files/config/privacy | Pass for source scope: fixed deletion targets, preserved settings modes and installed/source separation. |
| Secrets/errors/logging | No new credentials/body logs; required scan clean. |
| Build/package/dependencies | Final scratch artifact evidence retained; SEC-007 Low/open. |
| Business logic | Pass synthetically: repeatable setup, hold/login/toggle and installed-child identity. |

| ID | Severity/status | Owner |
|---|---|---|
| SEC-007 | Low/open, existing unlocked/unaudited dependencies | Switch/Tank |
| SEC-011 | High/existing acceptance to2027-03-09, unchanged | User |

No patch requested; no risk accepted/extended. Re-review final native/module retirement, not live adoption.

security gate (phase 6): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="linux-phase-7"></a>

## 2026-12-11 — Linux Phase 7

Provenance: `2026-12-11-sprint6-parity-phase7.md` (superseded file; original sign-off follows).

### Security Review: Phase 7 final source boundary

- **Verdict:** No blocking findings. **Reviewer/date:** Switch, 2026-12-11.
- **Target:** Remaining Linux module moves, helper argv/imports, parked trial and final package boundary. **Assurance:** L2, native/privacy boundary preservation.
- **Findings:** No new findings; SEC-007 Low/open, SEC-011 acceptance valid to2027-03-09, unchanged scope.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Reconcile7.3 empty production-duplicate ledger and final DRY gate | Now |
| Tank | Keep final SDLC/package evidence and remaining native checks explicit | Closeout |

#### Focused Evidence

Assets: private text, focused-field integrity and input-method restoration. Reviewed moved Linux
entry/restore/portal/replacer imports, runtime wiring, AST/source guards and final fixture map.
Threats: stale helper path or fixture escape, accidental native dependency in shared core,
shipped trial/compatibility copies, changed privacy/deletion behavior. No new runtime behavior,
privilege or external endpoint is introduced by these moves.

gi is confined to Linux, Qt to UI/system, ctypes to Windows, platform checks to system/composition;
no GTK or production spike import/root compatibility aliases remain. Runtime injects the same
Linux replacement, preserving private/explicit-retention/late-result and SEC-011/012/013 guards.
Restoration uses fixed argv for `sayso.linux.ibus_restore`, not shell. Explicit helper tests mock
Popen; controller fail-closed and field-replacement autouse barriers target the moved module.
Historical possible input-method impact remains unknown; no compensation was performed.

Unrun Windows trial,35 tests and guide moved together outside shipped package; reusable native/
key APIs remain without a production probe import. Vulture reads the real parked caller only as
static input. Trin final artifact evidence:132214-byte wheel,85entries/all77 modules byte-match,
Linux ports/Windows helpers present; root aliases/trial/spikes/tests/service/GTK absent.

Retained combined897 pass/1 skip/17 subtests includes35 parked tests; affected238 and boundary41
checks/lint passed. No unchanged tests rerun by Switch. Actual O1–O6 desktop/provider checks
remain unverified; no claim of full native parity from source/package success.

Hook enabled via `.githooks`; acceptance expiry checked, not near. Existing
`bobp make security-scan-secrets` **exit0, gitleaks8.30.1,305commits,no leaks**; diff check clean.
This is git-history secrets coverage, not dependency advisory or all untracked-content coverage.
No live app/model/device/config/input/install action or screenshot; `via` unavailable, file/rg
inspection used. No risk accepted or extended.

#### Checklist and Findings

| Area | Result |
|---|---|
| Imports/package/process | Pass: fixed moved helper argv, owned native boundaries, no probe/alias shipped. |
| Privacy/auth/authorization | Existing behavior preserved; no new credential/session/permission surface. |
| Secrets/errors/logging | Existing safe diagnostics retained; scan clean. |
| Files/config/business logic | Moves only; existing settings/private/replacement rules unchanged. |
| Dependencies/build | SEC-007 Low/open; no advisory claim. |

| ID | Severity/status | Owner |
|---|---|---|
| SEC-007 | Low/open, existing unlocked/unaudited dependencies | Switch/Tank |
| SEC-011 | High/accepted to2027-03-09, unchanged replacement scope | User |

No patch requested. Re-review later native/privacy changes and before installed/live acceptance.

security gate (phase 7): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="neutral-presentation"></a>

## 2026-12-12 — Neutral presentation seam

Provenance: `2026-12-12-neutral-presentation.md` (superseded file; original sign-off follows).

### Security Review: neutral presentation seam

- **Verdict:** No blocking findings. **Reviewer/date:** Switch, 2026-12-12.
- **Scope:** AppPresentation, frozen projection/copy intents, thin Qt binding, actual Widgets consumers and core presentation identity/privacy/choice queries. **Assurance:** L2, private-text/clipboard boundary.
- **Findings:** No new findings; existing SEC-007 Low/open, SEC-011 acceptance valid to2027-03-09, unchanged scope.

#### Next Action

| Who | Does what | Trigger |
|---|---|---|
| Morpheus | Review neutral seam's shared ownership and KISS/DRY design | Before further frontend experiment |

#### Focused Evidence

Assets are current/private passage text, model results and clipboard integrity. Boundaries are
core state to frontend projection and frontend IDs/revisions to copy/choice. Threats: stale UI
actions, arbitrary supplied text, private/closed snapshots, late clipboard effects and exposing
native/session internals through QML. No new frontend, IPC, native/provider/config boundary.

Plain presenter imports neither Qt nor gi and owns no second passage/job store. Frozen state
contains presentation values, not runtime/session/native objects. Qt QVariantMap is a copied
projection; explicit slots forward plain actions. Existing Widgets consume those same bindings;
notice/action logic moved once. No new body logging or provider/context rule added.

Copy/choice accepts result ID or recovery kind plus revision, never frontend text. It refreshes,
rejects closed/stale revision and resolves only current core payload. Opaque core passage identity
changes revision even when new passage text is identical. Private transition clears transcript,
diff/comparison/recovery/copy fields; choice additionally checks core can_choose, preserving fix,
replacement-in-flight and private refusal. Core choose now enforces that same eligibility.
Selection still updates core memory/clipboard only, never external-field replacement.

Automatic correction remains an immediate host intent from the existing core callback, refused
while closed/private. Close clears the exported snapshot, stops Qt timers and rejects later
effects; no QML slot supplies arbitrary clipboard text. Existing core session guards remain
responsible for generation-safe automatic correction production. QML is trusted host UI, not
a remote untrusted execution sandbox.

Read final code, Widgets signal paths and tests. Retained evidence: full894pass/1skip, final54
focused checks and QA real-QML binding/private/stale/closed/late-clipboard tests2pass plus lint.
No unchanged tests rerun. Offscreen/fake runtime/provider/native fixtures only; no live old-app,
log, device, owner config/input or install action performed by Switch. Earlier helper incident's
historical impact remains unknown. `via` unavailable; file/rg inspection used.

Hook/acceptance checked; existing `bobp make security-scan-secrets` **exit0,gitleaks8.30.1,
320commits,no leaks** (CHAT00:08:35). Diff check clean. Git-history secrets coverage does not
audit dependencies or every untracked file; SEC-007 stays open. No risk accepted/extended.

#### Checklist

| Area | Result |
|---|---|
| Input/authorization/business logic | Pass: IDs/revisions resolve current payload, core choice eligibility. |
| Privacy/clipboard | Pass synthetically: private/stale/closed guards, no frontend text injection. |
| Secrets/errors/logging | No new key/body log or diagnostic exposure; scan clean. |
| Native/provider/files/network | Unchanged; no new execution/permission surface. |
| Dependencies/build | No new dependencies; existing SEC-007 Low/open. |

No patch requested. Re-review changes to private projection or delayed host-effect dispatch.

security gate (neutral presentation): No blocking findings

Severity: Low | Verdict: No blocking findings | Owner: Switch

<a id="production-material"></a>

## 2026-12-12 — Production Material state/chat review

Provenance: existing Switch state and CHAT at 00:51:15; no separate source report existed. The following is retained historical review evidence, not a new review or current open task.

- **Latest production Material review (2026-12-12):** No blocking findings, state/chat only per KISS. Actual soleQGui/MainQML uses guarded neutral presenter, existingSettingsDraft and literal QTextCursor diff insertion (RichText enables formatting, model text never parsed asHTML); ID/revision/private/closed clipboard guards retained, stablecomparison model only projects data. Settings hidden/reveal key and cancel clears draft, safe status text; IPC_drop disconnects capturedcallbacks beforeDeferredDelete. QA892full+actualQMLsignal1pass/lint/finalwheel78Py+3QML retained; no tests/livePID/log actions by Switch. Scan324commits/no leaks,diffclean. Nonblocking hardening to conductor: Main.qml microphoneName external device text should explicitly Text.PlainText as oldWidgets did. No new report/framework/native scope, SEC007open/SEC011unchanged; historical IMimpactunknown.

Original chat verdict: `security gate (production Material): No blocking findings`.
