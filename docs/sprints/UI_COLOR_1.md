# UI-COLOR-1 shared visual measurement delta

2026-12-19, Morpheus with Smith visual guidance. **Owner thresholds approved; bounded
design ready for Smith sign-off.** No source edits, builds or app changes.

## Existing evidence

Jev exposes candidate probabilities with no red/amber/green thresholds in this repository.
BestCleaner validates0..1 and ranks full-precision scores; audio-level and fuzzy-fix thresholds
are unrelated. Owner now approves red raw score<0.3, amber0.3<=score<0.7, green score>=0.7.
Do not label any probability as absolute correctness. Thresholds affect visual tone only,
never winner selection; displayed rounding must not change the band.

Candidate already has seconds, score, pending, error and picked. Result projects those into
summary text and drops the numeric fields. ComparisonModel already carries picked/chosen;
the smallest seam is to preserve numeric/state fields through Result and existing projection
roles. Never parse summary strings or read comparison history back to drive UI.

## Minimum data and presentation contract

- Add nullable numeric score and response seconds plus bounded response state to immutable
  Result; preserve them in _result/_group_result. Project directly through ComparisonModel.
  Keep comparison model identities stable; no polling service or second results model.
- Retain existing timing semantics explicitly: group Candidate.seconds is elapsed from common
  race start; ordinary comparison seconds is measured provider duration. Label the current
  visualization accordingly. A track shows measured elapsed response time, not percentage
  completed or estimated model progress. Do not compare unlike baselines without labeling.
- Use one compact shared track above comparison boxes inside existing answerScroll, one labeled lane per participating
  model, seconds text and a finish marker at its observed duration. Shared scale derives
  from current finite observations, with a minimum nonzero bound; waiting/error/unavailable
  have explicit text/neutral markers, not a fabricated finish or zero-duration success.
  Keep stable model order and reserve lane space through waiting/results so cards do not jump.
  Shorter elapsed time means faster; longer bars must not imply better quality. Pending
  animation, if used, is indeterminate only. No additional backend calls/timers.
- Existing picked and chosen distinguish algorithm recommendation and owner selection.
  Use yellow/gold star for algorithm pick and a distinct green check for owner-chosen result;
  retain textual/accessible labels so color never carries the distinction alone. Do not merge
  algorithm-picked and owner-chosen meanings or replace the existing check with another star.
- Graph Jev probability with a stock bounded progress-style indicator plus existing numeric
  percentage. Null score means unavailable/not judged, neutral appearance, never0% or red.
  Tone uses owner-approved raw-value thresholds; rounded labels cannot alter band or ranking.
  Label it Jev probability for this comparison, not a universal quality grade.
- Listening microphone uses red through the existing state/asset rendering seam. Preserve
  off/connecting/offline distinctions; do not infer recording from transient SVG filenames.
  Reuse bundled asset support and stock Material colors; no platform branch or custom theme.

## Acceptance and limits

Focused lower-layer checks cover numeric projection, null/state cases, raw threshold boundaries
after approval and picked/chosen precedence. Existing QML tests cover graph/track labels,
waiting/error states, narrow layout and mic state; reuse geometry/accessibility coverage
instead of duplicating the comparison policy matrix. Preserve result choice/copy revision
guards and source privacy suppression. No change to ranking, logging, provider calls or
Linux/Windows behavior. Owner native visual acceptance follows conductor-coordinated launch.

The live app/build log remains owned by conductor. This document does not authorize a restart.
