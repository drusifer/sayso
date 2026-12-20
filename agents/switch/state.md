# Switch state

## Context
- **2026-12-20 replacement risk scope (unpack):** SEC-011 in `accepted-risks.json` covers Linux `fix` through 2027-03-09, with disposable-text trial first and disable on wrong removal. Changes to the field replacer, box memory, 30-second hold, or removed span trigger recheck. Windows replacement and Linux no-preview cleanup/prompt extend the recorded scope. Dec 20 directs implementation and the Bob checkpoint records an owner-led disposable native try after QA. The WIN-6 board and Sprint 8 story retain their separate Windows enablement gate. No expanded acceptance or release authority recorded.
- **2026-12-20 `*sec review` Windows BackSpace replacement + LL hooks (latest; supersedes "Windows replacement not accepted/not authorized" only in that the owner asked to have it tried, which is not a risk acceptance):** No High/Critical. `security gate (windows replacement): No blocking findings`. Evidence: lint incl. bandit PASS, 88 targeted tests PASS, gitleaks history PASS (112 commits; uncommitted diff NOT scanned, manual read only), `core.hooksPath` empty (Tank). Linux refactor behavior unchanged; SEC-011 re-check for field_replace.py: scope unchanged. No native run/hooks/keys.
  - SEC-018 Medium open (Neo): `win/native.py` `_InputHooks.watching` cannot see Windows silently removing a LL hook (LowLevelHooksTimeout), so presses() stays frozen and moved-on fails open; only the read-back remains. Fix: count own injected events in the hook, require seen == sent before replacing / late words; else `input_unknown`.
  - SEC-019 Medium open (owner informed, fix not required): residual BackSpace risk, `win/text_entry.py` `_replace` (check-then-send gap, stale UIA text, app's own BackSpace behavior, no verify, no Copy old text). Statement is in CHAT handoff/final reply; record only if owner says yes (not in accepted-risks.json; not High).
  - Low: late words typed after Enter/typing when cleanup off (no hooks) or nothing landed (`text_entry.py` `abandoned`); typed replacement length unbounded up to 64k (`replacement.py` removal_refusal); hooks installed/counting while focus is a password box (`begin_passage`); USER_GUIDE "presses no key" overstates (hook removal, touch/pen unverified).
  - SEC-014 (password probe silence) stays Medium open and now also governs text read/BackSpace.
- **2026-12-18 WIN-4:** Windows parity design reviewed; no blocking architectural findings. Single chronological review `reviews/sprint8.md`. Implementation gate remains pending; no tests/scans/native calls. Current code observations sent to Neo: sticky sensitivity, irreversible foreground abandonment, nonblocking UIA/primitive snapshots. core.hooksPath empty and legacy hook coverage routed to Tank. Existing SEC-011 expires 2027-03-09; Windows destructive replacement not accepted.

- **Sprint 6 review:** [sprint6.md](reviews/sprint6.md) is the single chronological security record: Windows design, Linux design/phases 0–7 and presentation follow-ups. All 12 former review bodies, dated verdicts/findings/evidence/limitations are retained there, plus the later Material state/chat sign-off. Past next actions and unverified checks remain historical, not current assignments.
- **Durable owner rule (2026-12-14):** One review Markdown file per sprint (`reviews/sprint<N>.md`). Append dated design, phase and re-check sections to that file; do not create another review document per phase. Keep individual findings separate. Root updated the sec skill contract; preserve this rule even if installed skills are regenerated.
- **Current project checkpoint:** Qt-only production Material presentation is complete at its recorded source/security gates; the owner accepted the UX baseline (“great it looks good”) after December 14 font/spacing corrections. No GTK fallback. No assigned security task. This documentation consolidation adds no security assessment, test/scan evidence, native-parity claim or risk acceptance.
- **Risk facts:** SEC-007 remains Low/open (unlocked/unaudited Python dependencies); SEC-008's hold-to-talk open-mic concern remains recorded. SEC-011 owner acceptance is in `accepted-risks.json`, granted 2026-12-09, expires 2027-03-09; warn from 2027-02-23. Wrong removal or expiry without renewal disables replacement. SEC-012/013 protections remain; no acceptance is expanded here. Earlier synthetic IBus restoration-helper impact remains unknown; no compensating input-method action.
- **Windows is parked:** [Windows design](reviews/sprint6.md#windows-design) retains SEC-014/015, C1–C3 and H1–H8. Reusable keys/native helpers remain; the trial/test/guide are under `spikes/windows_trial/`, outside the package. Windows execution is not established.
- **Documentation change (2026-12-14):** Consolidated 12 Sprint 6 review files into the one sprint record, deleted the superseded files, updated active pointers and preserved historical CHAT/diagrams. No runtime/source/dependency/finding/risk-record edits or tests/scans. Other sprints remain unchanged.

### Historical pre-Sprint 6 evidence

The following dated observations retain their original evidence. Earlier “not accepted,” “off,” absent-risk-file and pre-enable notes were superseded by the December 9 acceptance recorded below; they are not current replacement state.

- **Recent decisions:**
  - Sprint 5 Gate 2b re-check cleared for the BackSpace redesign (`security gate (design): No blocking findings`), addendum in `reviews/2026-12-08-sprint5-design.md` (C1-C4, H1-H4, H6). Enabling replacement is High, **not accepted**; stays off until the owner accepts the three-sentence statement there (<=90 days).
  - Sprint 4 Phase 3 Gate 5a (`*sec review phase-3`, Task 3.5) cleared (`security gate (phase 3): No blocking findings`). See `reviews/2026-12-08-sprint4-phase3.md`.
  - Sprint 4 Phase 2 Gate 5a (`*sec review phase-2`, Task 2.4) cleared (`security gate (phase 2): No blocking findings`). See `reviews/2026-12-08-sprint4-phase2.md`.
  - Sprint 4 Phase 1 Gate 5a (`*sec review phase-1`, Task 1.4) cleared (`security gate (phase 1): No blocking findings`). See `reviews/2026-12-08-sprint4-phase1.md`.
  - Sprint 4 Stage 1 Gate 2b threat model cleared (`security gate (design): No blocking findings`). See `reviews/2026-12-08-sprint4-design.md`.
- **Key findings:**
  - Sprint 5 Phase 4 Gate 5a (2026-12-09): `security gate (phase 4): No blocking findings`. `fix` is local (fix_match: re/difflib only, no I/O); `ENABLED=False` still first refusal; BackSpace count = code points back to match, newline/emoji/combining/ZWJ refused, SEC-012/013 intact; risk text carries the wrong-near-match clause. Low note: conjoining Hangul jamo (category Lo) pass the guard. Trin note (spoken fix names box words) judged in scope of the risk statement. Secret scan clean (256 commits). No tests run.
  - Sprint 5 Phase 2 Gate 5a (2026-12-08): `security gate (phase 2): No blocking findings`. Off verified: `ENABLED=False` is the first refusal and gates `holds_engine`; only `field_replace.py` forwards keys. C1, C3, C4, H6 pass by inspection; secret scan clean (254 commits). No tests run by Switch; review recorded here and in CHAT only.
  - **Fixed** `SEC-013` (Phase 3 Gate 5a): `replace_box` calls `memory.disturbed()` before the BackSpace loop; regression `test_a_fix_after_an_aborted_removal_forwards_no_key`.
  - Sprint 5 Phase 3 Gate 5a (2026-12-08): `security gate (phase 3): No blocking findings`. Italics are a display tag only (copy stays plain, anchored linear regex); display skip is test-only; secret scan clean (254 commits). No tests run by Switch.
  - **Fixed** `SEC-012`: `Source.at_cursor` plus uncut `target()` and selection check in `still()`.
  - **Fixed** `SEC-011`: three outcomes verified. "Refuse after one UNCERTAIN" NOT required (confirm-or-disable was dropped at the design re-check); SEC-013 covers the real hazard.
  - Before enabling: Switch re-review; owner accepts the ARCH 1 three sentences in `accepted-risks.json` (<=90 days). `ENABLED=False`.
  - Sprint 5 Phase 1 Gate 5a: `security gate (phase 1): No blocking findings` (H1-H4, C3, C4 pass; no delete/key-forward code; `bobp make security-scan` clean, 254 commits).
  - **Fixed** Medium: `SEC-009` (Codex adapter hardening) — verified in Phase 1.
  - **Fixed** Low: `SEC-010` (Prompt-mode defense-in-depth #1–#7 + 50k-char `_PROMPT_RE` test) — Phases 1–2 verified (#1, #2, #3, #5, #6, 50k-char test), Phase 3 verified (#4 sticky `sensitive` + live `private_field` drain/clear & Quit `_results` drain; #7 `docs/USER_GUIDE.md` terminal-newline & `agy` crash-residue disclosures); closed **Fixed** at Phase 3 Gate 5a.
  - Pre-existing Open Low: `SEC-007` (Python deps unlocked/unaudited), `SEC-008` (hold-to-talk open mic).
- **Important notes:** gitleaks 8.30.1, `.githooks/pre-commit`, and `core.hooksPath=.githooks` verified; `bobp make security-scan` clean (247 commits, 0 leaks); Phase 3 bandit clean; `nerd_dock/ibus_engine.py` untouched (`SEC-004` intact); no `accepted-risks.json` (no risk accepted).

### Historical parked Windows trial implementation review

- **Recorded evidence:** `security gate (phase 1): No blocking findings` (recorded in CHAT and here only). `sayso/win/{keys,native,trial}.py`, guide and tests: H1, H6, H7 pass; no hook, no logging/file/network, no elevation; GetAsyncKeyState reads only the candidate keys and modifiers. gitleaks clean (297 commits plus uncommitted); 68 trial tests pass. Info only: no same-window check between words (guide wording proposed to Neo); `C:\sayso-trial` likely writable by other local accounts (unverified); warns but continues if run elevated. Nothing run on Windows. No commit, no app code edits.

### 2026-12-09 Phase 5 Gate 5a (Task 5.3) - latest, supersedes "not accepted" notes above
- Owner accepted (dialog, reply "sure lets try it", confirmed in session log); recorded in `accepted-risks.json`, expires 2027-03-09 (warn from 2027-02-23).
- `security gate (phase 5): No blocking findings`. Landed tail is an exact suffix; paste-only source has at_cursor False; SEC-012/013 intact; secret scan clean (260 commits). No tests run.
- ENABLED may be set True once Trin 5.2 and Morpheus 5.4 pass (one-line change; the two tests pinning False and guide "This is off" follow).
- Low (docs): USER_GUIDE says terminals always use the last dictation; code uses typed text there, so replacement can run in terminals.

### 2026-12-09 Phase 5 gate (threat re-check)
- Owner Gate 2a: NOT adequate acceptance. Build Phase 5 with ENABLED False is fine; no accepted-risks.json entry. Needs one short plain statement shown to owner, reply recorded verbatim (then 90-day expiry, 2027-03-09 if accepted 2026-12-09). Task 5.3 code review of the diff still pending Neo's 5.1.

## Current Task
- **WIN-6 command provenance resolved on recheck:** Pre-input value capture and exact remainder proof address the prior SEC-012 follow-up. Reviewed targeted regression in source. Existing whole-control provider completeness, formatting, concurrent-write and timeout limits remain. No builds, scans, live input or acceptance change.
- **WIN-6 whole-control fix source follow-up:** No blocking findings for disposable plain-text trial. Shared removal of an assumed-landed unique spoken command can remove an identical pre-existing command when SendInput is accepted but application ignores it (SEC-012 follow-up). Provider truncation/format loss, compare/write race and in-flight timeout completion remain. Ordinary enablement remains open. Reused targeted evidence and lint, no new scans during Trin's build slot. See Sprint 8 review.
- **WIN-6 final source trial gate complete:** No blocking findings for the owner-led disposable native trial after D1–D6 and clipboard ownership fix. Sprint 8 review records wrong-destination/deletion and clipboard timing/format limits. Bandit 0 via final lint, gitleaks committed history 121 revisions clean. Uncommitted detector and native acceptance remain open. No risk expansion, live input, or source edits.
- **Replacement risk scope check complete:** Read SEC-011 record, Sprint 5 owner gate, WIN-6 board/story and Bob checkpoint. Findings sent to Bob. No code edits, builds, scans or native inputs; source review pending stable D1–D6 changes.
- **UX-IMPL-1 privacy/recovery review (2026-12-19):** Source read only; no blocking findings. Private state empties payloads, recovery Copy routes correct and revision-checked, Arimo fonts+OFL match google/fonts commit 903d466 by SHA-256. Low: persistent `state.error` makes `QtSession.toggle_mic` report failure and TUI keep stale red text (to Neo); info: wheel license metadata omits OFL-1.1. security-scan not run (Trin held builds): still owed.
- **COMPARE-1 security recheck23:29:** Schema-boundary correction resolved by exact fields/aliases/enums/finite values/selection validation and UTC start timestamp. Safe append reviewed, no changed-code blocker. History15pass1skip and affected103pass explicitly deselect held fixture; lint23:28:32 evidence reused. Overall test/anti-loop hold remains; no builds/reruns by Switch.
- **COMPARE-1 implementation preparation:** Append-only owner correction accepted; rotation advice superseded. Read current sink/paths/lifecycle, sent Neo continuation required schema/value validation (arbitrary dict sink currently accepts content fields). No demonstrated production leak; final gate pending tests/owner anti-loop approval. No builds/scans.
- **COMPARE-1 design reviewed:** Architecture clear; required metadata sink hardening sent to Morpheus/root (owned private directory, safe regular/no-link active/rotation files, private permissions, nonblocking failure). Record in sprint8.md. No builds/provider calls/artifact edits.
- **WIN-FIX-2 final security recheck22:58:** SEC-017 fixed; positive password survives optional metadata failures.28affected/lint22:58:12 evidence inspected, no reruns. No blocking findings under explicit owner independent Output policy. Review/finding updated.
- **WIN-FIX-2 preliminary review:** Owner approves unknown-focus Output; no policy objection. SEC-017 blocker: later metadata failure erases known password classification; Neo notified with narrow regression. No scans/builds/native actions; final gate after fix.
- **WIN-FIX-1 source security gate complete (2026-12-18):** Local Qt snapshot/Settings secret protection, public transcript-only fallback, separate editability and bounded landed inspected; no blocking findings. Trin source pass and Neo85/final27 checks/lint22:44:27 reused. No builds/probes/restart. Native self-focus retry pending; review appended to sprint8.md.
- **2026-12-18 WIN-7 final source gate complete:** SEC-016 fixed and regressions inspected. No changed-code blocker. History secret scan PASS (67 commits,22:27:30); Bandit from Neo passed lint22:26:13 accepted per existing SDLC. No added targets/hooks or redundant tests. ACL/native/peer-owner, uncommitted scan and SEC-007 limits explicitly retained in sprint8 review.
- **2026-12-18 WIN-7 preliminary implementation review:** Incomplete pending QA repairs and SEC-016 private/unbounded token.landed correction. Neo notified. Owned job and bounded COM worker reviewed read-only. No builds/scans; shared log Neo-owned.
- **2026-12-18 WIN-4 design complete (100%):** Architecture gate clear, not implementation acceptance. Preserve existing SEC-014/015 until actual code evidence reviewed.

- **Status:** Complete; documentation consolidation only.
- **Assigned task:** None.
- **Completed:** 2026-12-14.
- **Result:** One Sprint 6 review file with dated stable sections; superseded review files removed and current references updated. Original verdict/evidence content retained.
- **Documentation verification:** All 12 original report bodies match after heading/link relocation only; all 12 original gate lines and Windows verdict/C1–C3/H1–H8 retained. Twelve provenance sections plus one retained state/chat-only Material section have stable anchors. No dangling active references to deleted reviews; historical CHAT/diagrams and Bob checkpoint intentionally unchanged. Diff whitespace check clean; no tests/scans/build/runtime actions needed or run.
- **Blockers:** None.

## Next Steps
- **Latest:** Morpheus architecture handoff after the disposable trial gate. Owner performs disposable native try and stops on wrong removal. Re-review before ordinary enablement or after wrong removal. Existing SEC-011 record unchanged.
- **Current:** After Neo's D1–D6 handoff and Trin QA, recheck the stabilized Windows and Linux replacement diff against SEC-011/012/013/014/019. Use captured scan with build slot coordinated, append review to Sprint 8 record, and hand off to Morpheus. Owner native try uses disposable text and should include the BackSpace risk. Do not alter acceptance without the owner's explicit reply.
- **COLD START (2026-12-20 pack; supersedes older items below; no review assigned).** Reported by coordinator, not verified by Switch: input hooks were removed by user decision (SEC-018 moot; the hook-related Lows, SEC-019 wording and the drafted risk statement are stale), and Linux cleanup now deletes text.
  1. Open: re-check replacement on Windows and Linux from the current diff (what now detects that the user moved on; what deletes).
  2. Open: re-check the `fix` risk acceptance (SEC-011 in `accepted-risks.json`, expires 2027-03-09): its trigger covers changes to what is removed, and it does not cover cleanup deletion on either platform. Rate that and write a new statement if High.
  3. Still carried: SEC-014, uncommitted-diff secret scan gap, empty `core.hooksPath` (Tank).
- COMPARE-1 source security clear; conductor must resolve separate approval-held cleanup fixture and other gates. Do not interpret this review as approval to retry. Append-only history and Windows ACL/SEC-007/scan limits preserved.
- COMPARE-1: inspect persistence schema correction and authorized focused evidence; append final security verdict only after QA. Existing safe-open checks read, Windows ACL unclaimed; no arbitrary retention cap/deletion.
- COMPARE-1 implementation gate: inspect schema allowlist/content exclusion, safe file create/reopen/rotation, bounded outcomes/records, generation closure; no tests/scans until code is ready and build slot coordinated.
- WIN-FIX-2 security gate clear; Morpheus final check then conductor native retry. Preserve unknown-retention owner decision and known-password exception; no further code/scans assigned.
- WIN-FIX-2: verify SEC-017 correction preserving positive password despite optional metadata failure, plus narrow tests; append final review. Do not reimpose superseded unknown-retention policy.
- WIN-FIX-1: Morpheus final architecture review, then conductor-owned native retry. Preserve current runtime/log; no broader scan or privacy exemption needed.
- WIN-7 security complete: Morpheus architecture gate next, conductor reports native/coverage limits. Do not re-run unchanged scans or claim SEC-014/015 native acceptance complete.
- Final review: check SEC-016 fix/tests, QA clearance, run coordinated security scan, inspect final diff; preserve Windows ACL/pipe-owner limits and separate native acceptance.
- **Current Windows work:** Append next implementation review to `reviews/sprint8.md` after QA; inspect final diff and focused evidence, coordinate scans with shared build log, verify noted privacy/focus/UIA concerns and provider job ownership. No destructive Windows replacement approval inferred.

- Root finishes the requested prep-clear checkpoint after this handoff.
- On a future assigned Sprint 6 security review, append a dated section to `reviews/sprint6.md`; read only the relevant section and findings. Do not re-run completed gates or expand scope merely for consolidation.
- Windows stays parked until explicitly resumed. Preserve accepted UX and existing safety constraints; new runtime/install/commit/push actions need their own authorization.
- Re-check SEC-011 at its recorded trigger/expiry; no new acceptance was recorded by this documentation task.

*Last updated: 2026-12-14.*

### 2026-12-14 *sec review: uncommitted Windows-from-source diff (latest; Windows no longer parked)
- `security gate (windows diff): passed with Low findings`. No new High/Critical/Medium. SEC-014 and SEC-015 (Medium, open, README discloses) are not closed and not accepted.
- Low, open: (1) pipe name is predictable and neither end checks the pipe owner (`system/instance.py`); (2) detached launch lacks `-P` (`system/launch.py`, unmet H6); (3) Output text/Copy get unfiltered server words (`cleanup_mode.py` drain, unmet H1). Also H3: legacy key file still read on Windows.
- Evidence: throwaway test pipe on the owner's machine: DACL = owner only; connect via computer name/127.0.0.1 refused; Qt listens on a name another server holds. Cross-user squat not reproduced. No tests or secret scan run; no source edits.
