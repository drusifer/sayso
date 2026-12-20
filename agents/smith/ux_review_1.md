# UX-REVIEW-1 — coherent desktop layout

2026-12-19. Smith. Design recommendation; not implemented or native-tested.

## Evidence and verdict

Reviewed the owner's latest screenshot and shared Main.qml/DiffView.qml. Functionality is retained; visual acceptance is **not ready**. The screenshot shows readable larger text but weak grouping, floating metrics, scattered messages, and several answer panes showing the end rather than beginning. No live application action, build or source edit was performed. The accompanying HTML is a synthetic layout proposal, not a Qt rendering or production prototype.

## Prioritized findings

| Priority | Observation | Impact | Minimum coherent correction |
|---|---|---|---|
| P1 | Gemini/Codex/Inkling answers begin with clipped trailing content in the screenshot. DiffView assigns cursorPosition=firstChange and then contentY on every document change. | Reading starts at an unexpected position; appears to lose text. | New answer revision starts at the beginning. Remove automatic jump to first change; retain highlights. Same-revision refresh must preserve user's scroll and selection. Explicit future navigation may jump, but is not required now. |
| P1 | Status appears in the mic area, below preferences and among answer headers without one clear global destination. | User must scan several regions to know what happened or what to do. | Persistent application footer for operational status and actionable recovery; retain local field/model errors at their source. Define priority and persistence, not merely relocate strings. |
| P2 | Metrics float above independent outlined text boxes; only preferences have a distinct surface. | Controls, measurement and answers lack a coherent hierarchy. | Consistent Material surfaces for Dictation, Options, Output and Comparison; answer headers and bodies form one card each. Use stock Pane/Frame/ToolBar, restrained borders/elevation, no nested decorative frames or custom theme. |
| P2 | Fixed left allocation and large blank bottom space contrast with dense answer content. | Space feels unused while answers need room. | Left column has compact Dictation/Options cards and a vertically expanding Output card; right Comparison section uses remaining width and two equal answer columns. Do not inflate empty controls to fill height. |
| P2 | Metrics legend and controls lack section identity; extensive helper text competes with primary actions. | Slower scanning despite readable font. | Short visible headings; normal-size primary labels, secondary concise help. Keep controls, measurements and answers in consistent locations across states. |

## One layout contract

1. A compact full-width application ToolBar: SaySo at left, Settings and Quit at right. No large empty hero/header band.
2. Main area uses a consistent 16 logical-pixel outer gutter and 12–16 spacing. Wide layout has a roughly 340–400 logical-pixel left column and flexible right column. Exact minimum follows actual text/control metrics, never forces clipping.
3. Left: **Dictation** card with mic/status and compact device/meter/hotkey hint; **Options** card with existing hold/cleanup/model/compare controls; **Output** card with title and Copy in its header and readable expanding body. Preserve all current control behavior and privacy rules.
4. Right: **Comparison** section with the paired timing/Jev rows at its top, then two equal columns of answer cards. An unframed Pane/header ties measurements to answers; each answer has one visible card boundary, an identifiable header (checkbox, model, local status, chosen check, Copy), and one body without an extra TextArea frame. Algorithm pick stays in metrics, not duplicated in headers. Model names exist before first dictation; neutral waiting/off state remains visible.
5. A fixed **bottom status bar** spans the application and stays reachable while content scrolls. It is a real ToolBar/footer, not text at the end of a scrolling column. Use a short status icon + text and, only when needed, an existing recovery action. Wrap to two lines at narrow widths rather than truncate essential instructions.

## Status contract

- Priority: privacy/safety or blocking failure; then required recovery action; then active recording/processing; then last completion/ready state. Preserve the highest actionable state until resolved or the next explicit session transition.
- The mic card keeps its short state label (Listening/Mic off) because it identifies its control; the footer carries explanatory operational messages. Do not repeat the same paragraph in both places.
- Model-specific errors stay on the corresponding card; the footer may summarize that some models failed without duplicating every error. Settings validation remains in Settings.
- Recovery payloads and actions remain controlled by existing presentation/core revisions. Moving UI must not dismiss a warning, expose private text or change which text Copy uses.
- Footer uses accessible status announcements for meaningful transitions only, not meter ticks or every repaint; no focus stealing and no new event framework.

## Scrolling contract

- New answer content or passage identity: top of document, first line fully visible. Use answer-specific identity/content, never global PresentationState.revision, which changes when other models complete. Subsequent unchanged segments/projection/poll preserve scroll/selection. A new result cannot inherit the previous result's end offset.
- User wheel/keyboard scrolling within an answer stays under user control; model completion elsewhere does not move this answer. Text selection cannot trigger choosing a result.
- No automatic jump to changed text. Diff highlights remain. All answers keep stable body geometry across waiting/running/result states.
- At short/narrow sizes, section scrolling remains available with visible scrollbar affordance. App header/footer stay fixed; avoid forcing every card into the viewport by shrinking text. Nested answer scrolling is justified for long text but outer scrolling must remain discoverable at boundaries.

## Typography, accessibility and responsive behavior

Preserve system family and regular text, shared >=12pt base and larger OS preferences. Primary labels/measurements use base size; secondary help stays readable (>=11pt). Restrained headings may use size/spacing rather than an application-wide bold override. Material theme colors adapt to light/dark; yellow/green/red remain supplementary to numeric scores, star/check and text. Keyboard traversal follows visual order; Copy controls have model-specific accessible names and adequate hit areas. Focus indication is distinct from selected-answer indication.

When two answer columns cannot each maintain a readable width, use one column. When left/right sections cannot fit, stack Dictation/Options/Output then Comparison; preserve access to footer. Breakpoints follow content minimums and font scaling, not desktop OS. Do not introduce collapsible sections or new modes in this correction.

## Acceptance criteria

1. On first open with comparison enabled, all configured model names and neutral states appear; no speech or score required.
2. A long new answer with its first change near the end initially displays its first line. Same-revision updates preserve a manually scrolled position and selected text; next revision resets to top. Other-model completions do not move it.
3. Every operational message has the documented destination/priority; recovery actions stay visible in the footer at normal, short and narrow sizes. Privacy and local errors remain explicit.
4. Wide view has clearly grouped sections, equal answer columns, consistent margins and a useful expanding Output area. No duplicate algorithm pick/score widgets or nested decorative frames.
5. At 1180x840, 1000x740, 420px width and 18pt system text, controls and beginnings are reachable without horizontal scrolling or font reduction. Vertical scrolling is allowed and evident.
6. Keyboard focus, selection, Copy, checkbox/choice locks and known-password suppression retain current behavior. Light/dark states remain legible without color-only interpretation.
7. Owner reviews the proposed hierarchy before implementation and a real native rendered result afterward. HTML approval cannot certify actual Qt appearance or behavior.

## Handoff

Conductor presents this review and synthetic mockup. Morpheus checks feasibility within existing shared Qt projection/lifecycle; Mouse records the accepted scope; Neo implements the coherent increment, with targeted scroll/layout/status contracts and independent review. No application code has changed in this review.
