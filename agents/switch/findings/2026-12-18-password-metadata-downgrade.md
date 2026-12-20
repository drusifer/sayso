# SEC-017: Known password classification lost on later metadata failure

- **Severity:** Medium — known-password speech can be retained when optional metadata fails.
- **Status:** Fixed, source recheck 2026-12-18 22:58.
- **Verdict:** No blocking findings.
- **Date / author:** 2026-12-18 / Switch.
- **Affected:** `sayso/win/privacy.py`, `Privacy._read`.
- **Class:** CWE-359, sensitive information retention.

## Next Action

| Who | Does what | Trigger |
|---|---|---|
| Neo | Preserve positive password classification across later metadata failures | Before WIN-FIX-2 gate |
| Trin | Verify password=True then identity/editability failure remains sensitive | Fix validation |
| Switch | Recheck source and regression | Final gate |

## Evidence

Manual source inspection: _read reads CurrentIsPassword, then GetRuntimeId and _editable.
Any exception in the latter two enters the outer handler returning Focus(None,None).
Thus an already known password becomes unknown. Under the explicitly owner-approved new
policy, unknown focus permits retention, while known passwords must suppress it.
Confidence high from control flow; no native probes or secrets used.

## Impact and recommendation

UIA providers may fail individual property calls. Preserve the positive password boolean
independently of identity/editability; failure must not erase known sensitivity. Add one
narrow provider-adapter regression for subsequent metadata failure. No return to the
superseded unknown-focus suppression policy is requested.

## Risk Acceptance

Not accepted. Owner accepted unknown retention, not loss of known password evidence.

## Correction verification

Privacy._read initializes password state before the try and preserves positive password
classification in its exception snapshot; failed identity/editability remain unavailable.
Parameterized regression covers GetRuntimeId and GetCurrentPropertyValue failures after
password=True. Neo28 affected checks passed and lint passed22:58:12. Switch inspected source
and assertions without repeating unchanged tests. The known-password exception is preserved.
