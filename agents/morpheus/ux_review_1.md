# UX-REVIEW-1 technical feasibility

2026-12-19. **Approve bounded contract with the corrections below; owner hierarchy approval
and implementation gates remain separate.** Inspected Smith review/mockup and current shared
Main.qml, DiffView.qml, DiffDocument and presentation sources. No builds/source/runtime actions.

## Composition and KISS

Source evidence distinguishes the diagnosis: `ui/app.py` already selects QQuickStyle Material
globally with Dense variant, and Main.qml inherits Material.System. The inconsistent appearance
is composition—one elevated preferences surface versus floating groups and stock TextArea
frames—not evidence that only some controls use Material. Keep the global style; align surface
hierarchy and spacing instead of migrating styles or applying a custom theme.

Use ApplicationWindow header/footer ToolBars outside the existing content scroll areas.
Dictation/Options/Output may each use one stock Material surface; Comparison's outer group
should be an unframed Pane/header, with one boundary for each complete answer header/body.
The HTML's card.compare containing card.answer is illustrative and must not be copied as
nested decorative framing. Avoid a second framed TextArea inside each framed answer card.
Keep system fonts, existing controls, metric data, identities and single shared platform-neutral UI.

Normal Output has exactly one Copy in its header. Footer may move existing distinct recovery
actions, preserving the current normalized duplicate-payload exclusion and core revision/kind
routing. Do not reintroduce normal Copy cleaned beside Output Copy, or collapse distinct
old/said/unsent payloads into an ambiguous action. Model Copy remains per model.

## Scroll lifecycle

DiffDocument already avoids rebuilding equal segments. Remove automatic firstChange cursor
jump from DiffView and start newly rendered content at cursor/contentY zero after layout.
Never use global PresentationState.revision as a scroll-reset key: it changes when another
model completes or choice/metrics change. Use that answer's content plus existing passage
identity for genuine new-run reset; preserve unchanged content refresh scroll and selection.
If identical content arrives in a new passage, the new passage identity must still reset it.
Retain stable delegate model IDs and existing drag-versus-choice guards. Do not tie Output's
streaming append behavior to answer scroll policy; final/new Output can retain its current
start-at-top semantics while the owner dictates.

## Status lifecycle

Add one small immutable footer projection in existing toolkit-neutral presentation, deriving
from existing privacy/failure/recovery/processing/recording/completion sources. Resolve priority
there, not through QML substring checks. Reuse existing retained last-notice/session resets;
do not maintain a second warning queue, event bus or independent status history. Privacy and
blocking conditions outrank recovery, which outranks active work and ready/completion. A
completion must not hide unresolved actionable recovery. Local model errors and Settings
validation remain local; mic keeps its short state label.

Footer text wraps with bounded normal layout and accessible meaningful-change announcements;
meter/projection ticks cannot repeatedly announce unchanged text. Existing revision-protected
actions remain authoritative. Header/footer stay reachable at short/narrow sizes; inner answer
scrolling and outer section overflow remain available. Reserve answer body geometry across
states and allow Output to expand without stretching compact control groups.

## Focused evidence

Reuse geometry and copy/selection tests. Add one long-late-diff regression proving initial top,
same-answer scroll/selection preservation despite other model completion, and next-passage
reset even for identical content. Test footer priority/persistence in plain projection and
only necessary QML reachability/announcement wiring. Verify one normal Output Copy and all
distinct recovery routes. Real Qt/native owner acceptance remains required; HTML is not evidence
of Qt layout or accessibility correctness. No new platform code is needed.
