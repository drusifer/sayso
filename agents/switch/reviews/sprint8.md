# Sprint 8 security reviews

## 2026-12-18 — COMPARE-1 security correction recheck

**Changed-code security verdict: No blocking findings. Overall verification remains
incomplete for the separately approval-held cleanup fixture.** No builds or test reruns.

Inspected final History._validate and append_private source, lifecycle private/shutdown
integration, focused assertions and Neo continuation evidence. Persistence now rejects unknown
fields, arbitrary aliases/enums, invalid UUID/UTC timestamp, nonfinite/negative timing, scores
outside[0,1], duplicate candidates and inconsistent/multiple automatic selection. Record
bytes remain capped8192; registered candidate count bounded4. Content/error objects are not
serialized. UTC started_at is generated once per run; monotonic time remains ranking/duration
authority. Prior schema-boundary observation is resolved.

Append-only history remains untruncated and owner-managed. File checks cover private parent,
regular/single-link/no-reparse files, POSIX0600, no-follow/nonblocking where supported,
exclusive creation and pre/open/current identity checks. Full/short-write errors disable
recording with bounded content-free warning. Windows ACLs and guarantees against hostile
same-user directory replacement are not certified; no such assurance is implied by chmod.
Metadata still reveals usage/model/timing, so this is content exclusion, not anonymity.

Evidence: Neo focused history15pass1POSIXskip2subtests; affected103pass with the specifically
held fixture explicitly deselected; final lint23:28:32. Existing synthetic content-exclusion,
unsafe-path/permissions, short-write, supersession/late result and privacy/shutdown cases
were inspected. Counts overlap and are not summed. The held fixture was not run or approved
by this review. No new provider/device/native calls or unrelated scans.

SAST: Python Bandit passed within recorded final lint23:28:32. Prior history-only secret
scan and SEC-007 limitations unchanged. No new risk acceptance.

Next: conductor resolves the specific owner anti-loop gate; Trin/Morpheus complete their
independent verification. Security source clearance does not clear that procedural/test hold.

security gate (COMPARE-1 changed code): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Bob

## 2026-12-18 — COMPARE-1 implementation preparation

**Not a final gate.** Owner append-only accumulated-history requirement supersedes earlier
rotation/3MiB advice. No automatic removal, truncation or backup rotation is requested.
Opaque run IDs, finite bounded records and controlled disk failure remain appropriate.
Read current comparison_history, append_private and comparison lifecycle integration/tests;
no builds/scans/provider calls while test retry awaits owner anti-loop decision.

File boundary now checks owned private parent on POSIX, regular/single-link/reparse file
properties,0600, exclusive new creation, no-follow/nonblocking flags where available and
opened-versus-path identity before append. Existing history is not truncated. Windows ACL
assurance remains explicitly unclaimed. One small append write and disabled sink after error
avoid repeated failures; diagnostic excludes record and exception contents.

Required implementation correction sent to Neo continuation: enforce the metadata schema
at persistence boundary. History currently accepts any dict below8192 bytes; Run only bounds
model-name lengths/count. Primary/mode/outcome/reason/judge status/selection values are not
validated against registered aliases/enums. Current production call sites appear controlled,
so no actual secret leakage is demonstrated; however the promised content-exclusion invariant
should reject unexpected fields/arbitrary strings, nonfinite/out-of-range numbers and invalid
candidate inventories. Use a narrow validator, not a generic schema framework.

Final review must inspect the correction and focused safe-path/content-exclusion evidence
once testing is authorized. Prior history-only scan/SEC-007/native limits unchanged.

SAST: pending current implementation evidence; none run during review preparation.

Severity: Info | Verdict: Incomplete | Owner: Neo

## 2026-12-18 — COMPARE-1 design gate

**Verdict: No blocking architectural findings; required sink hardening below.** Reviewed
task.md and docs/sprints/COMPARE_1.md, plus actual system.paths.log_file implementation.
No product artifact edits, builds or provider calls. L2 privacy/file-boundary design review.

Metadata allowlist, bounded registered aliases, finite scores/timings, opaque run IDs,
explicit unavailable outcomes and one terminal event per generation are appropriate.
No transcript hashes, arbitrary exceptions, object serialization or extra judge requests.
Bounded rotation and failure isolation preserve primary comparison behavior. Private runs
are rejected or finalized without text; logs must not make stale results current.

### Required implementation hardening

Existing log_file only mkdirs the directory; it does not verify ownership/privacy on an
existing directory or ensure file0600. Ordinary rotating handlers follow paths. The sink
must validate an owned private directory, refuse symlink/FIFO/nonregular active and rotation
paths, and create/reopen files privately (POSIX0600), with safe-open/fstat or equivalent
race-aware checks. Preserve those properties through rotation; avoid opening a FIFO before
type validation. Fail logging with bounded content-free diagnostics rather than blocking
comparison. Do not claim Windows ACL assurance from chmod. Reuse existing path checks and
one small sink; no filesystem framework requested. Morpheus and conductor notified.

Synthetic validation must cover unsafe planted paths, private create/rotation, schema and
record-size bounds, log failure, and recognizable content exclusion on success/failure.
Metadata includes model choice and use/timing signals, so content exclusion is not a claim
of anonymity. No new network/export path is authorized.

### Next action

| Who | Action | Trigger |
|---|---|---|
| Morpheus | Carry explicit safe-file contract into final design | Before implementation handoff |
| Neo | Implement constrained metadata sink and focused path/content tests | COMPARE-1 |
| Switch | Review actual file operations and evidence | Implementation gate |

SAST: N/A design-only; implementation scanning/evidence remains pending. Existing SEC-007
and Windows ACL limitations unchanged. No new risk accepted.

security gate (COMPARE-1 design): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

## 2026-12-18 — WIN-FIX-2 final recheck

**No blocking findings.** SEC-017 corrected: positive password classification survives
subsequent identity/editability exceptions, which still forbid native insertion. Read final
source and parameterized regressions; Neo28 affected checks and lint22:58:12 pass. No
unchanged test rerun or unrelated scan. Earlier blocked review remains preserved below.

Owner-approved independent Output retention supersedes unknown-focus withholding. Known
password suppression remains sticky with visible status and one failure cue per session;
insertion guards remain separate. This does not promise detection of password fields whose
providers never report them. Existing native acceptance/ACL/scan limits remain unchanged.

SAST: Python Bandit passed within recorded final lint22:58:12.

Next action: Morpheus final architecture check, then conductor-managed owner retry.

security gate (WIN-FIX-2): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

## 2026-12-18 — WIN-FIX-2 initial bounded review

Owner policy in task.md supersedes earlier unknown-focus withholding: transcript retention
is independent of insertion; known-password suppression remains with sound/status feedback.
Reviewed shared drain/suppression, Windows adapter/probe, Trin QA and existing test/lint
evidence. No unrelated scans or reruns.

[SEC-017](../findings/2026-12-18-password-metadata-downgrade.md) requires correction:
known password=True can become unknown after identity/editability exception. Neo notified.
This is a known-password enforcement defect, not an objection to the approved policy.
Shared suppression clears retained transcript/session and deduplicates failure cue; insertion
guards remain independent. Positive native usability still awaits owner retry.

SAST: Python Bandit passed in recorded lint22:56:32; targeted tests do not yet cover SEC-017.

security gate (WIN-FIX-2): Blocked SEC-017

Severity: Medium | Verdict: Blocked | Owner: Neo

## 2026-12-18 — WIN-FIX-1 self-focus source gate

- **Verdict:** No blocking findings in bounded correction.
- **Reviewer / assurance:** Switch / L2 focused privacy-boundary review.
- **Target:** `system/qt_focus.py`, Windows host injection, UIA metadata and text-entry
  changes; task-linked Morpheus design and Neo self-focus report; Trin recheck22:45.
- **Findings:** No new findings; SEC-016 remains fixed.

### Boundary review

Own-window metadata requires actual foreground HWND match. Known Main surface and explicit
public roles permit transcript-only retention without UIA or SendInput. Settings visibility
blocks the Main fallback; semantic serverKey remains sensitive even with Reveal enabled.
Unknown metadata remains unknown; no broad own-process or generic container-public exception.
Inspection reads metadata and identity, not field values. Snapshot identities contain native
QObject identity but are not logged. Diagnostic logs contain booleans/reason labels/exception
class, not transcript, secret contents or window identity.

External editability is separate from privacy: supported metadata permits insertion;
public noneditable or failed insertion may retain transcript only. Retention still requires
public before/after snapshots, same identity/foreground and available desktop. Unknown
editability does not cause keys. Sticky sensitivity, stale-age, stop and abandonment checks
remain. Only successful actual insertion contributes bounded landed text; transcript-only
speech cannot be represented as inserted text for fix recovery. Destructive replacement
remains disabled.

### Evidence and limits

Source inspection plus Neo85 affected tests, final27 adapter/Qt metadata tests and
Trin independent source recheck; tests are overlapping and not summed. Real offscreen Qt
fixture covers Main/Output, Settings unknown and secret even revealed; native input/provider
calls are blocked. SAST: Python Bandit passed in final lint22:44:27. No unrelated scan or
unchanged rerun; existing history-only scan/dependency/ACL limits above are unchanged.
COM deadlock explanation remains a hypothesis, not a measured native diagnosis.
Actual owner self-focus retry remains necessary for usability acceptance.

### Next action

| Who | Action | Trigger |
|---|---|---|
| Morpheus | Final bounded architecture review | Before conductor-managed native retry |
| Bob | Preserve runtime/log ownership and arrange owner retry | After source gates |

No new risk acceptance or privacy waiver. Scope/evidence/ownership rubric checked.

security gate (WIN-FIX-1): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

## 2026-12-18 — WIN-7 final source security gate

- **Verdict:** No blocking findings in the changed-code scope.
- **Reviewer / assurance:** Switch / L2 native privacy and provider process review.
- **Target:** Current Windows parity working diff following Trin correction recheck.
- **Finding:** SEC-016 fixed; no new open changed-code blocker.

### Evidence and coverage

Re-read final text-entry/privacy/job-process edges, shared spawn/terminate, CLI resolution,
provider launch diffs, composition/presentation and privacy-buffer assertions. SEC-016 now
retains only confirmed public bounded text and clears on later sensitivity. Sticky sensitive
and abandoned tokens cannot resume typing. Word slicing preserves arrival time. Windows
replacement remains refusal/copy recovery, never a destructive key path.

Job assignment precedes execution; close kills only the owned job, including descendants
after parent exit. Native lifecycle tests and synthetic child containment evidence are in
Trin's QA report. No real provider, microphone, clipboard or SendInput performed by Switch.

`bobp make security-scan` PASS 2026-12-18 22:27:30: 67 commits, ~7.74 MB, no leaks.
This target scans history only; it does not certify the uncommitted working diff as secret-free.
SAST: Python Bandit passed within Neo's final `bobp make lint` at 22:26:13, accepted as
existing SDLC evidence; no redundant full lint run. Subsequent two neutral TalkMode strings
do not alter security behavior. Dependency advisory audit remains absent (SEC-007).

### Carry-forward limits

No Windows ACL claim follows from conditional Unix mode assertions. Existing named-pipe
peer-owner verification remains unresolved. core.hooksPath is unset and the legacy hook is
not installed in this checkout; no hook installation or scanner-mechanism expansion was
authorized in this final gate. These are recorded limitations, not silently closed findings.
The previously observed Windows detached launch now includes -P. No claim is made that
local process/environment compromise is prevented or that live native acceptance ran.
SEC-014/015 native acceptance is not closed by synthetic source evidence alone. Linux
SEC-011 risk acceptance does not enable Windows destructive replacement.

### Next action and sign-off

| Who | Action | Trigger |
|---|---|---|
| Morpheus | Final architecture review | Before source handback |
| Bob | Report native acceptance and security coverage limits accurately | Handback |
| Switch | Re-review process/privacy boundary changes | Future modifications |

No new risk acceptance. QA corrected affected modules without repeating unchanged full suite;
this security verdict uses that bounded evidence. Earlier incomplete review is preserved below.

security gate (WIN-7): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Morpheus

## 2026-12-18 — WIN-7 implementation preparation

**Status:** Incomplete; QA is blocked and Neo is repairing the integration findings.
Read `agents/trin/win7_qa.md` and inspected current Windows privacy/text-entry/process edges,
shared process helpers and provider launch changes. No builds/scans while Neo owns build log.

New [SEC-016](../findings/2026-12-18-win-passage-retention.md): private/unknown speech is
retained in token.landed before privacy confirmation; buffer is unbounded. Neo notified
with minimal correction and synthetic regression requirements. Must fix before acceptance.

Owned process design is present: child suspended before assignment, job kill-on-close,
resume after assignment, failure teardown and fixed argv; real containment evidence belongs
to QA's synthetic Python-child tests. Privacy probe now uses one bounded COM-owning worker
and primitive identity; timeout disables further requests, no per-timeout worker growth.
These observations do not constitute a final source or native gate.

Windows ACL assurance remains unverified by Unix chmod assertions; tests must not present
0666/0600 as proof. Prior pipe-owner and credential-path observations remain carry-forward.
Final scan and final diff inspection await QA completion.

SAST: Python pending final scan; prior Neo lint pass is not an independent scan in this review.

Severity: Medium | Verdict: Incomplete | Owner: Neo

## 2026-12-18 — WIN-4 design

- **Verdict:** No blocking findings in architecture.
- **Reviewer:** Switch. **Assurance:** L2 design review; native input and private dictation require explicit boundaries.
- **Target:** Architecture delta WIN-4 in `docs/sprints/USER_STORIES_SPRINT8.md`.
- **Findings:** No new design defects. Implementation acceptance remains separate.

### Next action

| Who | Action | Trigger |
|---|---|---|
| Neo | Implement the stated privacy, passage and owned-process contracts | WIN-5/6 |
| Trin | Verify synthetic privacy/focus/lock and descendant cleanup regressions | Implementation gate |
| Switch | Review final diff and scans | After QA |
| Tank | Reconcile absent core.hooksPath and legacy secret-hook coverage | Tooling gate |

### Scope and threat model

Assets are dictated text, model credentials, target application integrity and availability.
Untrusted boundaries are focused apps/UIA providers, incoming STT words, provider executables
and their descendants. STRIDE-style disclosure, spoofed/stale focus, tampering through
unintended insertion, privilege crossing and resource exhaustion were considered.
The architecture requires explicit non-password checks on both sides of delivery, sticky
sensitivity, irreversible passage invalidation, bounded UIA, fixed argv/stdin and Windows
job ownership before execution. These are sufficient design constraints. No automatic
Windows destructive replacement is authorized; existing Linux SEC-011 acceptance expires
2027-03-09 and does not authorize Windows replacement.

### Method and coverage

Manual architecture and illustrative current WIN-3 source inspection only. No builds,
scans, native input, clipboard, microphone or provider calls; Neo owns the build log.
SAST: Python GAP for this design-only gate; final code SAST/scans pending. This is not a
source-security or native acceptance verdict. Existing dependency audit gap SEC-007 remains.
`core.hooksPath` was empty; existing hook uses legacy `gitleaks protect`; Tank notified.

### Area checklist

| Area | Design result |
|---|---|
| Input/injection | Pass: fixed argv/stdin; target and age checks |
| Authentication | N/A: no authentication protocol redesign |
| Authorization | Pass: native adapter checks target/privacy; no elevated mutation |
| Secrets | Pass: no new credential creation/disclosure in design |
| Privacy | Pass: private/unknown suppress all retained/model/copy channels |
| Errors/logging | Pass: explicit missing-provider and unknown-field statuses |
| Dependencies | Existing audit gap; no dependency-clean claim |
| Build/CI | Implementation gate pending; hook gap routed to Tank |
| Processes/network | Pass: owned jobs before execution and bounded teardown |
| Business logic | Pass: immutable abandonment and copy recovery |

### Implementation follow-up, not design defects

Current WIN-3 source still needs verification against its design: foreground mismatch
must abandon permanently; sensitivity must be sticky; UIA on the Qt thread with COM-object
snapshots does not yet demonstrate nonblocking stop or the primitive snapshot contract.
Neo and conductor notified. These observations do not approve the current implementation.

### Sign-off

Re-review required after implementation and QA. No new risk acceptance. Documentation
rubric checked for scope, boundaries, evidence limits, ownership and consistent verdict.

security gate (design): No blocking findings

Severity: Info | Verdict: No blocking findings | Owner: Neo

## 2026-12-20 — WIN-6 replacement trial recheck

- **Verdict:** No blocking findings for the bounded owner-led trial on disposable text. Ordinary enablement remains a separate owner decision.
- **Target:** Final D1–D6 and clipboard-ownership changes in the uncommitted working tree. L3 review covers document integrity, edit destination, password metadata, clipboard contents, and uncertain delivery.
- **Evidence:** Manual review of the shared replacement policy, Windows UIA and SendInput, Linux IBus forwarding, and the cleanup/recovery caller. Windows 361 targeted passes and 1 skip, 6 focused clipboard passes, and lint evidence are from the implementation and QA handoffs. Ubuntu 24.04 WSL 168 targeted passes are synthetic Linux evidence.
- **SAST:** Python Bandit 0 findings on the final lint run. `bobp make security-scan` found no leaks across 121 committed revisions. The uncommitted diff was manually reviewed and remains outside that detector's coverage. Dependency audit (SEC-007) and local Git hook configuration remain open. No live input, provider, clipboard, or desktop test in this review.

### Findings and limits

| ID | Material risk or safeguard | Trial disposition |
|---|---|---|
| SEC-011 | Linux no-preview cleanup/prompt newly sends BackSpaces before committing output. Both the enlarged Linux scope and changed Linux fix trigger recheck. Linux invalidates memory before deletion and reports interruption as uncertain. | Existing acceptance covers Linux fix through 2027-03-09 under its recorded conditions. Keep broader enablement acceptance open. |
| SEC-012/013 | Fix verifies the current source and suffix. Windows updates retained source after full native send and invalidates it on an uncertain partial send. | Safeguards verified in source. OS send is an indication of delivery and cannot confirm the editor's resulting text. |
| SEC-014/019 | Known password is sticky and blocks mutation. A failed UIA read can allow prior typed text to stand in for current evidence, including when an unknown focus is in the same foreground window. A caret/selection change, unsupported app behavior or differing emoji deletion can produce wrong removal. Key modifiers held at dispatch are refused. | Medium residual risk under disposable trial scope. Keep one plain editor focused and stop on wrong removal. No extension of accepted risk. |
| Clipboard | Newlines and tabs use a timed system clipboard paste on Windows. History/sync may retain these contents, a slow editor can receive the restored contents, and app exit can reduce SaySo-owned mixed clipboard formats to plain text. Shutdown checks ownership before acting. | Keep the trial clipboard and dictated content disposable. Native timing remains unverified. |
| SEC-018 | The low-level input hooks are absent from the final path. | Prior hook-removal finding no longer applies. |

### Next action

Morpheus records the trial boundary and superseded design clauses. The owner performs native acceptance using a disposable document after the risks above are explained. Re-review after wrong removal or before ordinary enablement. No acceptance record was amended.

security gate (WIN-6 disposable native trial): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: the user

### 2026-12-20 — Windows whole-control fix follow-up

Manual review of `win/privacy.py`, `win/text_entry.py`, `win/replacer.py`, and the shared `fix_delivery.py` preparation. Windows fix requires the original foreground window and current keyboard-focused, enabled, writable, positively non-password UIA Edit with matching runtime identity. ValuePattern compares the entire supplied old value before SetValue and checks its return value by rereading. No fix fallback sends keys, reads a document range, or pastes automatically. Windows cleanup/prompt and bounded Linux IBus remain separate delivery paths.

**Medium, SEC-012 follow-up:** Windows records accepted SendInput as landed without confirming the insertion. The shared whole-control source removes a unique occurrence of that command anywhere in the value. A silently ignored command can therefore cause removal of an identical pre-existing occurrence. Seek positive insertion provenance before ordinary enablement and offer copy recovery if unavailable. The before/after comparison does not solve occurrence provenance.

**Remaining trial limits:** The 9,996 UTF-8 byte limit excludes likely oversized provider values but cannot prove completeness or preserve editor formatting. A provider may return a shorter, lossy value. The value check and write are separate operations, so an intervening edit can race. A timed-out verification cannot proceed to SetValue after the worker deadline, but a call already in progress can complete later and is reported uncertain. The owner should use disposable plain text and stop on wrong removal.

Evidence reused for this read-only review includes 326 Windows passes, 1 skip, 238 Ubuntu WSL passes, and final lint. SAST: Python Bandit 0 through lint; earlier Gitleaks run on unchanged committed history found no leaks across 121 revisions. The detector does not cover the uncommitted diff. Native provider behavior remains unverified.

security gate (WIN-6 whole-control disposable trial): No blocking findings

Severity: Medium | Verdict: No blocking findings | Owner: the user

**Command provenance recheck, 2026-12-20:** Resolved in source. The first recognized fix chunk captures the bounded original value before input. Removing the single matching command from the later value must reproduce that original exactly. Missing or ambiguous proof uses copy recovery. Reviewed the targeted regression in `tests/test_win_replace.py` and reused the final lint and focused QA evidence. No new builds or scans. Existing provider completeness and concurrent-write limits remain.
