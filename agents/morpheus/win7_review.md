# WIN-7 architecture review — 2026-12-18

**Final verdict: APPROVE for source architecture (2026-12-18).** Trin's correction recheck
passes automated Windows source acceptance; Switch's final WIN-7 gate has no blocking
changed-code findings and closes SEC-016. Re-read their reports and final affected source;
no builds repeated. Earlier observations below retain the correction history.

**LOOP_IMPL:** TFIRST=A, VERIF=S, MODUL=S, REGRESS=A, BUDGET=S. Targeted regression evidence
and independent review are sufficient for this source gate; no final all-green full-suite
run or fresh Linux execution is claimed. Test counts overlap and must not be summed.

## Final owner-requirement assessment

- Platform selection occurs at startup/composition; native host and system adapters own
  OS policy. Shared feature pipeline and presentation do not branch on Windows identity.
- One runtime assembles cleanup, comparison, First/Best, prompt and deterministic fix;
  the reduced Windows NoCleaner runtime is deleted. This meets the DRY requirement without
  a registry, event framework or parallel frontend.
- Shared lifecycle operations express preview intent and input stopping. Native adapters
  implement the different delivery semantics; no platform-flavored lifecycle flag remains.
- Process spawn/termination and executable resolution are native edges; provider protocols
  stay shared. Windows job ownership precedes execution and covers descendant cleanup.
- Timestamp preservation is fixed at the Word edge and covered through the real shared
  queue. SEC-016 bounded-public-retention correction and neutral TalkMode failure strings
  are present in the final source. No remaining architecture blocker found.

**Limits retained:** Windows automatic destructive replacement is disabled; cleanup/prompt/fix
use honest recovery/copy paths where insertion cannot safely complete. Native mic/STT/model,
target-app/password/focus/lock behavior and Linux execution still need their respective
acceptance evidence. Windows ACL, pipe-peer verification and hook/audit limitations remain
exactly as Switch records; this architecture gate does not close them or authorize release.

## Blocking finding

Arrival-age protection is lost through the real shared queue. Windows host wraps speech in
`Word` carrying `arrived`, but `Session.receive()` slices it into plain strings. Windows
`_target()` then substitutes the current time for absent metadata, accepting words older
than five seconds. Preserve timestamp through chunking at the edge or with a semantic
delivery envelope; do not add Windows checks to shared features. Regression must exercise
receive/queue/drain with an expired arrival, not only call the adapter directly. Neo notified.

## Architecture assessment

**Correction checked:** Neo preserves arrival timestamp in `Word.__getitem__`, entirely at
the Windows edge. Added real Session.receive/drain regression advances a fake clock by six
seconds and asserts no typing or retained transcript. Source inspected; Neo reports affected
slice 26 passed/1 skipped. This resolves the architecture finding; QA/security verdicts remain
pending and no tests were rerun by Morpheus.

The owner-requested platform boundary is substantially implemented: startup selects host,
shared runtime receives it, one cleaner/comparison/fix composition replaces NoCleaner,
native adapters provide input and process behavior, and UI receives shortcut data.
Uniform begin/input-stopped operations replace the earlier platform-flavored lifecycle flag.
System filesystem/IPC/process adapters remain OS edges; these branches are appropriate.
Windows NoReplacement honestly preserves copy recovery without a destructive-replacement claim.

The earlier minor TalkMode finding is resolved: failure messages now use neutral shortcut
wording, and UI shortcut labels remain injected data.

## Remaining gates

Trin's correction recheck and Switch's final source gate are complete. Conductor may hand
back the source result with the limits above; Mouse owns canonical task status. Native
microphone/provider/focus/password/lock acceptance remains separate from source tests.
