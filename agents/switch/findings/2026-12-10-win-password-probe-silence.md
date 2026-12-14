# SEC-014: Windows password probe can read "no answer" as "not a password box" (ARCH_SPRINT6 section 4, ADR-0020)

- **Severity:** Medium - password words could be kept, shown and copyable in Output text (memory only, local) when an app does not answer or has not woken its accessibility.
- **Status:** Open - design wording confirmed 2026-12-10 (ARCH_SPRINT6 section 4, ADR-0020, with Switch's corrections); implementation verified at Phase 2a Gate 5a
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-10 / Switch
- **Affected:** `docs/sprints/ARCH_SPRINT6.md` section 3 (`password.py`), section 4 table, section 8 ADR-0020, open risk 3
- **Class / reference:** CWE-636 (not failing securely)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Morpheus | Add the NOT_PASSWORD definition below to `password.py` and ADR-0020 | Before Phase 2 |
| Neo | Implement it; Trin asserts each non-answer case gives UNKNOWN with a fake automation object | Phase 2 |
| Switch | Check at Gate 5a; ask the owner to try browser password boxes right after opening the browser | Phase 2 |

## Evidence

- **Detect:** UI Automation properties have defaults; `CurrentIsPassword` is False when a provider supplies nothing. The design reads `IsPassword` and names three values but does not say which answers are NOT_PASSWORD. ADR-0020 says "positively not".
- **Observed:** document review only; nothing run on Windows.
- **Confidence:** High for the default-value behaviour (documented API); Low for which apps are affected until the owner tries.

## Impact and Reachability

Reachable whenever dictating into a password box of an app with weak or lazy accessibility. Nothing is sent anywhere extra; the exposure is the window and clipboard.

## Recommendation

- **Fix:** NOT_PASSWORD only if all hold, otherwise UNKNOWN: the focused element was obtained; `IsPassword` was read with `GetCurrentPropertyValueEx(..., ignoreDefaultValue=True)` and is a real False; the element is not a bare window or pane. Require the same focused element and foreground window before and after typing. Probe once at Start/key press so a browser wakes before the first word.
- **Verify:** fake-object tests; owner try in Phase 2.
- **Alternatives rejected:** keeping no Output text at all on Windows (loses 20.8). Cost of the fix: more apps will show "not kept"; 22.5 already says so.

## Risk Acceptance

Not accepted. Apps that report a password box as an ordinary one stay undetected (story 22.6 discloses it).
