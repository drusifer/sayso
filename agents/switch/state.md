# Switch state

## Context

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

- **Status:** Complete; documentation consolidation only.
- **Assigned task:** None.
- **Completed:** 2026-12-14.
- **Result:** One Sprint 6 review file with dated stable sections; superseded review files removed and current references updated. Original verdict/evidence content retained.
- **Documentation verification:** All 12 original report bodies match after heading/link relocation only; all 12 original gate lines and Windows verdict/C1–C3/H1–H8 retained. Twelve provenance sections plus one retained state/chat-only Material section have stable anchors. No dangling active references to deleted reviews; historical CHAT/diagrams and Bob checkpoint intentionally unchanged. Diff whitespace check clean; no tests/scans/build/runtime actions needed or run.
- **Blockers:** None.

## Next Steps

- Root finishes the requested prep-clear checkpoint after this handoff.
- On a future assigned Sprint 6 security review, append a dated section to `reviews/sprint6.md`; read only the relevant section and findings. Do not re-run completed gates or expand scope merely for consolidation.
- Windows stays parked until explicitly resumed. Preserve accepted UX and existing safety constraints; new runtime/install/commit/push actions need their own authorization.
- Re-check SEC-011 at its recorded trigger/expiry; no new acceptance was recorded by this documentation task.

*Last updated: 2026-12-14.*

### 2026-12-14 *sec review: uncommitted Windows-from-source diff (latest; Windows no longer parked)
- `security gate (windows diff): passed with Low findings`. No new High/Critical/Medium. SEC-014 and SEC-015 (Medium, open, README discloses) are not closed and not accepted.
- Low, open: (1) pipe name is predictable and neither end checks the pipe owner (`system/instance.py`); (2) detached launch lacks `-P` (`system/launch.py`, unmet H6); (3) Output text/Copy get unfiltered server words (`cleanup_mode.py` drain, unmet H1). Also H3: legacy key file still read on Windows.
- Evidence: throwaway test pipe on the owner's machine: DACL = owner only; connect via computer name/127.0.0.1 refused; Qt listens on a name another server holds. Cross-user squat not reproduced. No tests or secret scan run; no source edits.
