# WIN-FIX-2 bounded design review

## Final source verdict — 2026-12-18 22:59

**APPROVE. LOOP_IMPL TFIRST=A VERIF=S MODUL=S REGRESS=A BUDGET=S.** Read final
shared drain/suppression, Windows metadata/delivery, simplified local Qt adapter and
affected assertions. Trin final correction review PASS22:57 and Switch final recheck
clear/SEC-017 corrected confirmed. No builds repeated; WIN-UI-1 Copy presentation work
is separate and not certified by this review.

The final code meets the owner's AND contract: shared transcript accumulation no longer
uses native insertion results as permission. Explicit known-password evidence alone sets
sticky suppression with visible status and one cue; unknown/no destination retains Output.
Closed/superseded sessions remain excluded. Optional insertion retains native target, age,
lock and stop checks; landed records actual insertion only. SEC-017 preserves a positively
known password result when a later metadata query fails.

KISS/DRY: one shared transcript policy serves both platforms; no desktop exception, public
role allowlist or fallback pipeline remains. Local Qt code now supplies only own identity,
known secret detection and no-self-injection; it remains useful to avoid self-UIA and protect
the revealed Settings secret. OS behavior remains at the edges. Shared policy tests and
narrow metadata/adapter tests follow the requested Test Pyramid.

Evidence comprises Neo87pass1skip, affected assertion corrections8pass and security
correction28pass plus final lint22:58:12; overlapping runs are not summed. Source gates
do not establish native desktop acceptance or a fresh Linux run. Owner desktop retry
remains required. The old desktop-only proposal below is historical and withdrawn.

## Superseding owner correction — transcript first

**Final decision: APPROVE bounded implementation.** Owner confirms suppression only for
positively known password fields. This resolves the pending question in the historical
correction text below. Unknown/missing/noneditable focus permits normal shared transcript
and cleanup behavior; it is not sensitive merely because metadata cannot be obtained.

### Final minimal contract

1. Shared drain records received text independently of native delivery return/success/refusal.
   Preserve normal closed/new-session/cancel lifecycle; do not revive cancelled sessions.
2. Positively known password evidence before or after optional delivery sets the existing
   sticky session-sensitive state. Clear retained Output/session memory and preserve existing
   model/copy suppression for that state. Native adapters must not mark unknown as sensitive.
3. Native target/focus/age/lock/stop guards govern insertion only; they cannot discard the
   received transcript from the shared display path. `landed` tracks actual insertion only.
4. Keep one Transcript/Session and the existing sensitive-state policy. No fallback pipeline,
   shell-classification machinery or additional user mode. Align Linux and Windows through
   that semantic contract; retain their different native input mechanics at the edges.
5. Simplify the own-Qt edge to verified own HWND/focus identity, positive semantic secret
   detection and prevention of self-injection. Remove the superseded public-role/Main-surface
   classification. Avoid self-UIA while retaining known-secret detection, including revealed
   serverKey; no need to establish that every focused control is public to show the transcript.

Reuse shared core tests to prove transcript retention for absent/refused/noneditable/unknown
delivery and known-password sticky suppression. Narrow native tests protect insertion guards,
actual-only landed tracking and positive secret metadata. Preserve accepted SaySo/T3 behavior.
Trin/Switch/source review precede owner desktop retry; conductor owns app/log coordination.

**The desktop-exception proposal below is superseded; do not implement it.** Owner now
requires transcript retention independently of missing/unknown/noneditable focus and optional
insertion. Known-password exception is awaiting the owner's answer; no dependent privacy
decision is approved here. App remains running; this is read-only design work.

Use the existing single Transcript/Session pipeline. Shared receive/drain owns recognition
text; native delivery is an optional effect. Its success, refusal or unavailable destination
cannot be the permission to display Output. Remove the current use of commit_passage's
bool/None return as display authorization rather than adding another fallback path or model.
Identity, age, lock and stop guards continue to govern native insertion at the edge.
Unknown privacy must no longer be silently translated into a display-suppressing sensitive
state. Confirmed-sensitive handling and its model/copy consequences await the owner answer.

No shell-class allowlist or public-desktop discovery is needed to retain speech. Reassess
the local Qt self-focus classification: remove it if it has no remaining explicit password
or safe insertion consumer after the policy decision; preserve only those demonstrated
edge responsibilities. Shared feature/UI code remains platform-neutral. Use the same shared
retention contract on Linux and Windows; native insertion mechanisms remain different.

Proposed tests reuse core transcript tests for missing/refused/noneditable destinations,
with narrow edge tests proving no unintended typing. Add no duplicated UI policy matrix.

## Historical proposal (withdrawn)

2026-12-18. **Approve diagnosis-first desktop-only edge proposal; final classification
must be grounded in observed metadata.** Task/Neo state and current source inspected;
owner accepts SaySo/T3 focus. Desktop log establishes valid identity with unknown privacy,
but does not yet identify the desktop control type. No source edits, builds or native probes.

Neo may gather bounded content-free role/class/focus/privacy-known/shell-ownership metadata
under conductor runtime coordination; no text/value/name/runtime-ID logs or diagnostic framework.
Then classify only an observed noneditable desktop surface with positive shell foreground/
desktop ancestry, focused-child ownership and explicit not-password metadata. Shell window
ownership alone is insufficient. Exclude rename/edit/search descendants and unknown metadata.
Do not generally allow List/ListItem or Pane/Window from this one desktop reproduction.
WorkerW/GetShellWindow differences require actual ancestry evidence, not guessed class names.

This is transcript-only: no SendInput or landed text. Preserve before/after identity/privacy,
lock, stop, age and sticky sensitivity guards. Existing shared retention logic stays unchanged.
Use narrow native classification/delivery regressions; reuse shared policy coverage. Source
review and owner desktop retry remain separate gates.

## Same/similar Linux logic

Linux IBus commit_passage already returns public retention independently of whether commit
has an insertion target. WIN-FIX-1 aligns Windows with that same semantic contract and the
same CleanupMode transcript pipeline. WIN-FIX-2 should only supply trustworthy desktop focus
metadata to the existing Windows adapter. Copying Linux IBus discovery into Windows or
extracting a new generic fallback policy would add duplication/abstraction without a consumer.
No Linux change or native Linux retest is implied.
