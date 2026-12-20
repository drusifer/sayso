# SEC-016: Windows passage retains private text in landed buffer

- **Severity:** Medium — private dictated words remain in a long-lived passage object despite no-retention behavior.
- **Status:** Fixed (2026-12-18 final source recheck).
- **Verdict:** No blocking findings.
- **Date / author:** 2026-12-18 / Switch.
- **Affected:** `sayso/win/text_entry.py`, `commit_passage` and `private_field`.
- **Class:** CWE-359 sensitive information retention; unbounded buffer is related resource-exhaustion concern.

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | Append landed text only after public confirmation, clear on sensitivity, cap retained length | Before WIN-7 closes |
| Trin | Assert private/unknown and later-sensitive tokens contain no landed text; exercise overflow | Fix validation |
| Switch | Inspect correction and evidence | Final security gate |

## Evidence

Manual source inspection: `commit_passage` appends to `token.landed` immediately after SendInput,
before reading post-delivery privacy. The not-keep branch clears BoxMemory but not landed.
Later `private_field` sensitivity similarly leaves landed intact. No length bound is applied
to this buffer, although the shared session text is capped. Confidence high; no native input
or real secrets used. Source is being edited by Neo; this records the reviewed pre-fix state.

## Impact and Reachability

Normal password/unknown-field dictation can retain private text in the active passage.
The UI hiding Output is insufficient to meet the stated no-retention contract. Continued
dictation can grow the buffer beyond shared input limits. No demonstrated external exfiltration.

## Recommendation

Retain only confirmed public text, clear prior landed content whenever sensitivity becomes
sticky, and bound accumulation with fail-closed overflow behavior. Verify through synthetic
token inspection and existing shared privacy tests. No broad new privacy framework needed.

## Risk Acceptance

Not accepted.

## Fix verification

Final source appends landed only after explicit public confirmation, clears on delivery
sensitivity and later live private-field detection, and caps at MAX_INPUT_CHARS. Overflow
discards the buffer permanently for that passage. Existing adapter regressions explicitly
assert empty landed for password/unknown/later sensitivity and no partial tail after overflow.
Neo's final adapter/flow/owner slice passed 26 tests, 1 skipped; Trin independently inspected
the correction. Switch re-read source and assertions without redundant test execution.
