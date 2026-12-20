# WIN-FIX-1 bounded design review

2026-12-18, Morpheus. **APPROVE for implementation under the contracts below.**
Read task.md owner clarification, Neo state and agents/neo/win_self_focus.md, current
Windows privacy/delivery and QML Settings/Main. No app probes, builds or source edits.
The COM self-dispatch deadlock is a source-backed hypothesis, not a measured root cause.
The independently confirmed requirement is public self/noneditable focus transcript recovery.

## Boundary and delivery contract

Keep one shared transcript/cleanup pipeline. Native metadata must distinguish privacy
(public/private/unknown) from delivery eligibility (editable/transcript-only/unknown).
Public noneditable focus can permit retention without SendInput. Do not mark such text as
`landed`: fix recovery must distinguish transcript-only speech from text actually inserted.
Unknown privacy still forbids retention. Unknown editability never authorizes key injection.
No platform or own-window branches belong in CleanupMode, presentation or QML.

Windows host composition injects the local Qt metadata edge. For own windows, match the
actual foreground HWND and obtain a primitive focus identity/privacy snapshot on Qt's GUI
thread without waiting for its own COM UIA provider. Do not classify every own-process
window as public. An active Settings popup can share the Main HWND: inspect popup/focus
state before any trusted Main-surface fallback. The serverKey control stays sensitive even
when its Reveal checkbox changes echoMode to Normal; classify semantic secret identity.
Metadata failure, unrecognized controls/containers and destroyed objects fail closed.

For external public-but-noneditable destinations, use positive focused-control metadata.
Window/Pane IsPassword=False alone is not enough to certify its focused descendant.
No generic container-public fallback. Preserve identity and privacy checks before/after
transcript permission as for input, plus desktop, stale timestamp, stop and sticky sensitivity.
Focus changes never revive an abandoned passage. No unbounded UIA retry or worker creation.

## Bounded verification

Reuse shared transcript/privacy policy tests. Add narrow metadata/delivery contracts:
verified own Output/Main focus retains with zero UIA/SendInput; active Settings secret and
revealed secret remain private; unknown focus refuses; external verified public noneditable
focus retains without insertion; actual editable external behavior is preserved; changed
identity/desktop and stale words refuse. Verify transcript-only tokens have no landed text.
One real local Qt fixture is appropriate to exercise popup/focus metadata, with native input
and providers blocked. Owner self-focus retry follows source reviews and conductor-managed
app/log handling. No native acceptance claim from the synthetic tests.

This extends the existing edge adapter contract; no extra feature pipeline or platform
framework is required. Switch reviews privacy classification and Trin verifies fixtures.

## Final source review — 2026-12-18 22:46

**APPROVE. LOOP_IMPL TFIRST=A VERIF=S MODUL=S REGRESS=A BUDGET=S.** Trin source
recheck PASS and Switch bounded security gate clear confirmed. Read final Qt metadata,
Windows injection/privacy/delivery code and tests; no builds repeated. Existing 85 affected
tests, final 27 adapter/Qt checks and lint22:44:27 are overlapping evidence, not added totals.

The correction stays at the Windows/Qt edges. `win.host` injects the local metadata reader;
the shared transcript pipeline is unchanged. Foreground HWND and actual focus identify own
controls; unknown own metadata does not fall back to COM. Settings blocks public-container
fallback, with the revealed secret still sensitive. Delivery eligibility is separate from
privacy. Transcript-only words never enter SendInput or landed text. There is no second
transcript model, editable-Output rewrite, new user mode or speculative abstraction.

The real offscreen Qt test exercises the otherwise risky own-window/Settings metadata seam;
narrow adapter tests cover delivery and existing core tests retain policy ownership. This
meets KISS/DRY and the owner's Test Pyramid requirement. No architecture blocker found.

Linux relevance: the shared Output pipeline already permits public transcript retention
when its input adapter cannot insert text. Linux IBus commit_passage already returns public
retention independently of whether a current target accepts input; the Windows correction
aligns with that contract. No Linux implementation change or native Linux retest is claimed.
The suspected self-UIA threading failure remains a hypothesis; actual owner self-focus retry
is still required. Conductor owns restart/log preservation and native acceptance.
