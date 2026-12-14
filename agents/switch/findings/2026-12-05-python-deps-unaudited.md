# SEC-007: Python dependencies are unlocked and not part of security-scan

- **Severity:** Low — no known advisory today, but a new or compromised release would be installed without any gate.
- **Status:** Open
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-05 / Switch
- **Affected:** `pyproject.toml:23` (`typesafe-sdk>=0.7` and the other open ranges), `Taskfile.yml:116-119`
- **Class / reference:** CWE-1357 (reliance on an insufficiently controlled component)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Switch | Add a lockfile-based `security-scan-python` target and include it in `security-scan` | Next sprint |
| Tank | Record the lockfile and gate in `docs/SDLC.md` | With the target |

## Evidence

- **Reproduce / detect:** `bobp make security-scan` runs gitleaks only; no `uv.lock` in the repository.
- **Observed:** Ad hoc `uvx pip-audit -r <19 pinned versions from the installed pipx environment> --no-deps --disable-pip`: "No known vulnerabilities found". typesafe-sdk 0.7.6 metadata names TypeSafe AI, MIT, repository `github.com/typesafe-ai/typesafe-sdk-python`; a text search of its source found no subprocess, eval, pickle or telemetry use.
- **Confidence:** High for the gap; Medium for provenance (local metadata only, not checked against the publisher).

## Impact and Reachability

Runtime dependency that receives the TypeSafe key and dictated text. `pipx install` resolves the newest matching release each time.

## Recommendation

- **Fix:** Add `uv.lock` and the scan; consider `typesafe-sdk>=0.7,<0.8` as it is pre-1.0.
- **Verify:** `bobp make security-scan` runs both scans and passes.
- **Alternatives rejected:** None

## Addendum 2026-12-10 (Sprint 6, Windows dependencies)

- **Observed:** `PySide6-Essentials` 6.12.1, `sounddevice` 0.5.6, `comtypes` 1.5.0 all ship wheels; resolving the whole Windows set (25 packages, Python 3.13) and `uvx pip-audit` on it: no known vulnerabilities. Provenance not checked beyond PyPI metadata. `sounddevice`'s wheel carries a PortAudio binary.
- **Fix (added):** bound the new ones (`PySide6-Essentials>=6.8,<7`, `sounddevice>=0.5,<0.6`, `comtypes>=1.4,<2`); when `uv.lock` is added, scan the Windows resolution too; mark `openai` and `typesafe-sdk` `sys_platform == "linux"` since Windows imports neither (Linux installs unchanged).
- **Next Action (added):** Morpheus decides the markers and bounds before Phase 2; Tank declares them in Phase 0/2.

## Addendum 2026-12-10 (Sprint 6 Phase 0, Task P0.4)

- **Observed:** bounds and markers declared as decided (`win32` for the three new packages; `openai`, `typesafe-sdk<0.8` `!= 'win32'`). `uv pip compile` plus `pip-audit` for Windows (3.13: 8 runtime, 35 with dev), Linux (3.15: 19, 47) and the installed venv: no known vulnerabilities. Linux runtime resolve identical before and after.
- **Still open:** no lockfile, no `security-scan-python` target.

## Risk Acceptance

Not accepted
