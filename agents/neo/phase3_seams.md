# Phase 3 implementation handoff

Built 2026-12-10; independent Trin/Switch/Morpheus gates pending.

- Moved the native replacer to `sayso/linux/field_replace.py`; replacement outcomes and the disabled port live in pure `replacement.py`. Runtime injects the Linux implementation. No compatibility re-export.
- `CleanupMode` now asks `commit_passage` for explicit Boolean retention permission, including raw delivery. Private words never enter session/transcript/model memory. Earlier public words retain their existing behavior; private finish still clears the transcript.
- Extracted fix preparation into `fix_delivery.prepare`, once. The private-field callback runs after reading the source, preserving the existing transition guard. Hold/cursor/selection/invalidate-before-delete and late-result behavior remain covered by existing fake-field regressions.
- Added `system/procio.py`: bounded reader queue and writer, strict JSONL or one-shot reading, deadlines and sanitized failures. `acp_transport`, `cleanup`, `codex_server`, and `other_models` share it and owned-group termination. No `select` pipe loops or other production `killpg` sites remain. POSIX group termination is exercised; Windows tree handling remains outside this Linux phase.
- Protocol flags, fresh model sessions, tool denial, input/output caps and body-free errors remain in their existing adapters. No real model or native desktop action was performed.

Evidence:

- Cleanup/fix/replacement affected run: **215 passed, 6.01 s**. Initial failures found a stale test logger path, an over-clearing regression and private-check ordering; all were corrected without removing assertions.
- Six synthetic-child tests cover stderr flood, stdout cap, newline-free one-shot output, strict unterminated RPC rejection, blocked stdin, descendant-held pipes/reaping, and close waking a blocked reader. Initial missing-module red confirmed before implementation.
- Adapter affected run: 54 passed/1 skipped; three fake-connection tests were updated from inline `killpg` assertions to connection-close ownership, then **14 passed, 0.77 s** for Codex/procio.
- `bobp make lint`: **PASS**, 22:36:49. New process code is B or better; no broad suppressions. Existing deferred Qt UI annotations are unchanged.
- `bobp make test ARGS='-q --durations=10'`: **828 passed, 1 skipped, 17 subtests, 16.92 s**. Full output at `build/build.out`.
- Source sweep and `git diff --check` clean. Tests use fake field/bus/model resources or owned synthetic children. Controller fixtures retain their Popen barrier against the restoration helper.

No active commands or mutations remain. Qt screens/settings/meter/setup and owner desktop/model acceptance remain later-phase work; this is not a full parity claim. Parent routes Trin, Switch (H5/H6 and SEC-011/012/013), then Morpheus.
