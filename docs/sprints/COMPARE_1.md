# COMPARE-1: Jev tie ordering and comparison measurements

**Source:** Owner request and equal-score clarification, 2026-12-18; [COMPARE-1](../../task.md).  
**Status:** Tier 2 product/design proposal; independent Smith and Switch reviews pending.  
**Authors:** Cypher (product); Morpheus (design).

## Goal

When Jev gives candidates equal probabilities, prefer the response that actually completed first. Give the owner a content-free record of comparison quality signals and timing so they can assess model performance across runs.

## Assumptions made for the owner

- Quality means the available Jev probabilities for that comparison, not an absolute quality grade or independently established correctness.
- Missing scores remain explicitly unavailable; recording a run does not initiate extra model or judge requests.
- Logging is local metadata collection through existing facilities; remote analytics and a reporting UI are outside this increment.

## Story COMPARE-1: Understand comparison quality and speed

**As a** SaySo user comparing cleanup models, **I want** equal Jev scores to favor the first completed answer and each comparison to record its available measurements, **so that** I can choose models using evidence about both results and delay.

### Acceptance criteria

1. **AC1 — Exact ties:** Given valid equal full-precision Jev scores, the earlier completed candidate ranks ahead of the later completed candidate. Model configuration order and UI callback delivery order must not override actual completion order.
2. **AC2 — Unequal scores:** Higher Jev probability retains precedence when underlying scores differ, including when rounded display values look equal. Existing score presentation need not change.
3. **AC3 — Per-run measurements:** Each comparison run produces a distinguishable metadata record with participating model identifiers, available Jev probabilities, elapsed response times with documented units/baseline, completion ordering, and bounded outcome classifications. Records distinguish separate runs and do not mix their results.
4. **AC4 — Unavailable measurements:** When Jev was not called, fails, or supplies no usable score, the record explicitly represents unavailable scores and the reason as a bounded classification. Failed, cancelled, or superseded runs are recognizable; they must not be recorded as successful scored comparisons. No score is invented and no provider request is added solely for logging.
5. **AC5 — Content exclusion:** Records contain no transcript, prompt, surrounding context, candidate output, credentials, or raw provider error text. Tests with recognizable synthetic sensitive strings demonstrate exclusion on success and failure paths.
6. **AC6 — Existing behavior:** Recording failures do not prevent comparison results from being displayed or chosen. Existing user-choice locks, stale-result handling, password suppression, and normal comparison failure/recovery behavior remain intact. Records cannot make stale results current.

## Out of scope

- WIN-UI-2, provider changes, new judging calls, changes to the Jev prompt or scoring model, and absolute quality claims.
- A dashboard, exports, remote telemetry, or historical log migration.
- New platform-specific ranking or logging implementations.

## Open questions

No unresolved owner decision blocks this product draft. Owner wants accumulated local history without automatic deletion. Record/schema bounds limit individual writes, not history retention. The design below defines storage, outcome vocabulary and deterministic ties; implementation acceptance remains separate.

## Design

### 1. Scope and boundaries

Extend existing Race/Candidate timing and BestCleaner score mapping. Comparison remains the
owner of each displayed run; provider workers report measurements, never inspect UI state.
No provider/judge calls, prompt changes, platform branches or telemetry framework are added.
Local records describe observed Jev probabilities, not objective quality. User selection and
existing stale/private guards continue to own displayed/chosen results.

### 2. Timing and ranking contract

Capture completion using monotonic time immediately after the provider call returns or throws,
before formatting, logging, queue insertion or UI callbacks. Keep Candidate.seconds relative
to Race.started for group races; this already gives a common baseline. Preserve raw precision
for decisions. Record a completion timestamp/offset before publication where the separate
Comparison workers and primary callback currently have different duration baselines.

In BestCleaner, group identical successful output strings as today. Each distinct answer's
completion time is its earliest producing candidate's completion. Validate Jev probabilities
as finite numbers in [0,1] with exactly one per distinct answer; unusable distributions enter
the existing judge-failure recovery path, not a fabricated ranking. Select highest raw score;
only exactly equal scores use earliest completion. If measured completion values are exactly
equal, use stable configured model order as deterministic fallback, explicitly documented as
indistinguishable timing. Do not use rounded percentages, display summary strings or callback
arrival order. Identical-output producers share the returned score but **exactly one producer
is picked**: earliest completed among the highest-scoring producers, then configured order
only for indistinguishable completion timestamps. Deduplication applies to Jev's input, not
to winner identity. When only one distinct answer exists, keep Jev uncalled and choose its
earliest producer with reason single_answer and score null; do not fabricate a score.
Do not reorder visual cards unless existing display behavior already does so: this tie rule
determines the selected answer, not a new UI layout.

### 3. Run ownership and measurements

Reuse Comparison generation as the in-memory lifetime boundary, with a random opaque run ID
for persisted correlation across launches. A comparison begins when enabled Comparison.start
actually starts work, not when a waiting box is drawn. There is no record containing dictated
text. Group Best/First supply their existing candidate measurements; the primary is not called
twice and no second race is created. Hook measurement updates at computation/publication,
not in results property polling or QML rendering.

Maintain one small metadata accumulator per active comparison, containing only the fields
below. A start record makes interrupted process runs recognizable; emit exactly one terminal
record on completion, cancellation, supersession or shutdown. First remains open for its
already-running slower candidates until settled or the existing deadline; a timed-out run
must not wait indefinitely for callbacks. Existing sync/lifecycle paths can finalize deadlines;
no new scheduler. Freeze terminal metadata and ignore late updates for that run. A new run
must not receive measurements from the previous generation, even for identical input text.
Do not correlate by transcript equality or persist a transcript hash.

For ordinary comparison, reuse each worker's existing provider duration and capture its
completion offset from the common comparison start separately. Primary callback must carry
its worker-side completion timestamp, not timestamp callback delivery. For Best/First,
Candidate.seconds already measures offset from the race start: record its baseline explicitly
and translate completion to the comparison run origin where needed. Do not silently describe
group elapsed offsets as exclusive provider execution duration. Judge time stays separate.

### 3.1 Per-invocation seam decision

Use explicit optional keyword-only `measure=None` through `ModelChoice.clean`, group
`clean`, `ModelGroup._race` and `Race`. ModelChoice forwards it only to ModelGroup;
leaf provider `clean` contracts remain unchanged. Comparison.start's existing callable
report carries its generation-bound measure callback. CleanupMode passes that callback
for measured orchestration calls only, leaving ordinary unmeasured calls unchanged.
No signature introspection, mutable model-global observer, context-local state or
transcript-key correlation is needed. Capture the selected cleaner for the invocation.

Race worker closures retain that invocation's callback and emit only registered model,
seconds, completed_at and bounded outcome fields after capturing completion. Best/First
emit score/automatic-selection updates through the same callback; never pass whole
Candidate objects, text or exception strings to it. Callback/sink failures are isolated
from provider results. Comparison.sync finalizes deadlines through existing polling;
CleanupMode.sync calls it before its empty-result-queue early return, so unanswered
comparisons do not require a UI read or another completion to finish. Per-run locks/generation
checks freeze terminal state and reject late updates. This is the minimum explicit seam
needed to distinguish overlapping identical-input invocations.

### 4. Record schema and local sink

Use versioned append-only JSON Lines at the existing platform user-log location named
`comparisons.jsonl`. Preserve accumulated history: no rollover, truncation, backups or automatic
deletion. Bound each record and its candidate list; history size is owner-managed. No remote
sink/export/UI. Initialize one small metadata-only writer at composition and inject a callable;
tests use an in-memory sink. No generic analytics service, event bus or new package.

The log-path helper alone is not a secure open contract. Validate the existing directory with
`private_directory` (or equivalent), refuse links/reparse aliases and unexpected nonregular or
multiply-linked files, and validate ownership where supported. Reuse `owned_file` for basic
checks, with the stricter POSIX file0600 requirement; its ordinary-file mode check alone does
not establish confidentiality. Create directory0700/file0600 and preserve that on every reopen.
Open append without following links; verify the opened handle is the same regular owned file
that was checked, closing on mismatch. Prevent a planted FIFO/device from causing a blocking
open. Refuse unsafe paths rather than replacing or chmodding unrelated files. Windows remains
subject to the recorded ACL-assurance limitation; do not equate chmod with ACL verification.
Use the platform filesystem edge for native mechanics, not feature-level OS branches.
Unsafe/open/write/full-disk failures disable the sink or return bounded failure without
preventing comparison display/choice. No retry loop or unbounded error logging.

| Field | Allowed value |
|---|---|
| schema, event, run_id | 1; start/finish; opaque generated ID |
| mode, primary | Existing bounded CLEANUP/PROMPT and registered cleaner alias |
| selected_models, selection_reason | Empty list or exactly one registered winning producer alias; jev_score, completion_tie, first, single_answer, none |
| outcome | completed, partial, failed, cancelled, superseded, shutdown, private |
| judge_status | scored, not_requested, single_distinct_answer, unavailable, failed, invalid_scores, cancelled |
| elapsed_ms, judge_ms | Nonnegative finite monotonic elapsed values; null where unavailable |
| candidates | Fixed bounded list of participating registered model aliases and measurements |
| candidate fields | model, outcome, elapsed_ms, timing_basis, completed_ms, completion_order, score, selected |
| candidate outcome | success, failed, unavailable, timeout, cancelled, pending |
| timing_basis | race_start or provider_start, matching the existing producer |
| score | Full-precision finite Jev probability or null; judge_status explains absence |

Completion order is derived from raw completion times with the documented equal-time fallback,
not callback sequence. Start records may have pending/null measurements; terminal records must
classify pending work as timeout/cancelled as appropriate. A start lacking finish indicates an
interrupted process, never a successful scored comparison. Scores arriving after terminal
closure are ignored; no extra request is made to obtain them. Disabled comparisons and private
passages rejected before Comparison.start produce no comparison run; if privacy invalidates an
active run, finalize it as private without content. Distinguish unavailable model from provider
failure using known control flow, never by parsing raw exception text.

Persist the automatic selection explicitly: at most one candidate has selected=true, including
when several producers returned identical text. All producers retain their own timing and
shared valid score. A scored tie must be distinguishable from a unique score winner;
judge failure has empty selected_models and reason none. These fields describe the algorithm's
decision, not a later manual UI choice. A user choice never changes historical automatic
selection or makes a stale candidate current; no user-choice telemetry is introduced here.

Whitelist fields explicitly: never serialize Candidate/Result/session objects wholesale.
Exclude cleaned/error/note/context/text, prompts, tokens, provider arguments/config values,
credentials and unbounded strings. Registered app aliases identify models; do not log arbitrary
user-supplied model configuration as identifiers. Cap candidates/record bytes using the existing
registered model inventory. Sink exceptions must be contained so result display/choice proceeds;
report only a bounded logging-failed diagnostic, never the failed record or exception body.

### 5. Failures, verification and build impact

No new runtime, dependency or build mechanism. All validation uses existing make targets.
Focused tests cover exact tie with reverse configured order; callback order deliberately
different from measured completion; rounded-only equality; identical-answer grouping; equal
timestamp fallback; invalid scores; and capture before slow logging/publication.

Measurement tests cover ordinary comparison plus existing Best/First paths without duplicate
calls, missing/failed judge, cancellation/supersession/late callbacks, timeout and log failure.
Use recognizable synthetic secrets in every source text/error field and verify none enters
serialized records on success/failure. Validate schema allowlist, finite values, units and
record bounds and append preservation in a temporary directory. Test unsafe planted files,
links/FIFOs where supported, directory/file permissions, reopen checks and full/write failures.
Verify multiple runs remain in the same history without truncation. Reuse existing privacy/user-choice/stale core tests;
add only the narrow metadata lifecycle assertions. No real provider requests in tests.

### 6. Decisions and handoff

Completion time is captured where work finishes because UI callback order can be delayed.
Separate timing_basis avoids changing existing timing labels or pretending unlike baselines
are equivalent. Start/finish JSONL records with bounded entries preserve accumulated history
without a database or arbitrary deletion policy.
This is a single comparison-owned record, not duplicated per UI and cleaner. Smith reviews
understandability; Switch reviews metadata exclusion, file bounds and lifecycle before Neo
implements COMPARE-1. ARCH self-check: BOUND/FLOW/FAIL/USER/DECS/FEAS satisfied at design level;
source acceptance remains pending independent implementation gates.
