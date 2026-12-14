# UAT: Sprint 6, SaySo on Windows

*   **Build**: uncommitted Sprint 6 tree on `main` over `47ff811`; Linux, Python 3.15.2 (3.13, which the owner installs, was only syntax-checked)
*   **Date / tester**: 2026-12-10 / Trin
*   **Method limits**: nothing ran on Windows. Fake libraries and fake key state only. No Win32 call is verified.

## Phase 1: the trial (`STORY-SAYSO-19`)

**Verdict: FAIL** (D1, D2). The code's Win32 declarations and layouts check out.

### Scenarios

| ID | AC | Scenario and expected outcome | Evidence | Verdict |
|---|---|---|---|---|
| P1-01 | 19.2 | Three candidates, no Win+Z; hold types until release; tap types once, second press stops; each chord member counts as a release | `test_win_keys.py`, `test_win_trial.py`; end to end through the real `run`, `Trial` and `Native` over `fake_windows` | PASS |
| P1-02 | 19.4 | Only own keys (and modifiers, disclosed in the guide) read; no file, socket or other key sent; stdlib only | `test_only_its_own_keys_are_ever_read`, `test_it_opens_no_file_and_no_socket`, import test with `-E -S`; inspection | PASS |
| P1-03 | 19.5 | Taken key named with its error; all taken exits 1; keys released after Ctrl+C or a crash; no handle left open | `TestRun`; end to end probe | PASS |
| P1-04 | 19.2 | Refused keystrokes and unreadable elevation are reported; typing never raises | end to end probe | PASS |
| P1-05 | ADR-0019 | 12 declarations, constants, `INPUT` 40, `MOUSEINPUT` 32, `KEYBDINPUT` 24, `MSG` 48, `TOKEN_ELEVATION` 4 bytes against the documented Win32 signatures | inspection (from knowledge, not fetched) and `TestLayouts` | PASS |
| P1-06 | 19.1 | Owner step 3 followed literally: only the inner `sayso` folder, bare interpreter (`-S`, empty environment) imports and starts | printed "This trial runs only on Windows.", exit 2 | PASS |
| P1-07 | 19.3 | Following "Try it" yields a correct answer for "exact?" while holding | end to end probe: a 3 s hold types 8 of 15 words | **FAIL (D1)** |
| P1-08 | 19.3 | "Modifier stuck?" is never reported for a key the owner is holding | `test_a_quick_chord_press_is_not_reported_as_a_stuck_modifier` | **FAIL (D2)** |

### Defects (@Neo `*swe fix`)

*   **D1, `docs/WINDOWS_TRIAL.md` "Try it"**: "hold the key for about three seconds" types only `Hello, World! Is it OK? Café naïve façade;`. The curly quotes, `’`, `€`, `@`, the emoji and `done.` are never typed under a held key, and "Exact means the text matches the line the trial printed" makes every hold read as not exact. The full line needs about 4.7 s. Expected: two holds, one short (about 2 s, typing stops at release; exact means the start of the line) and one long (about 6 s, whole line).
*   **D2, `sayso/win/trial.py` `Trial.press`**: pressing `Ctrl+Alt+Space` less than about 1 s after the previous run ended checks modifiers while the owner holds them and prints `modifiers still down afterwards: Ctrl, Alt` under the previous run. This is false evidence for 19.3.

### Notes (not gating)

*   A tapped run left open is ended by any candidate key, so the owner's next hold of another key types nothing and no `Run` line appears for it. The guide could say so, or the line could name the key that stopped it.
*   If the whole project folder (itself named `sayso`) is copied into `C:\sayso-trial`, the command fails with `No module named 'sayso.win'`. Step 3's stated check catches it; the parenthesis could say to `cd` into the copied folder.
*   `tests/test_qt_smoke.py` wait change: accepted. The one-pass version, rebuilt in a scratch copy, failed 8 of 9 full runs; the new one had no failure in over 50. The assertion is unchanged and still fails after 2 s. Phase 2b window tests need the same pumping.
*   Separate intermittent failure in `test_cleanup_window.py` (`test_transcript_view_scrolls_to_top_on_replacement_and_bottom_on_append`, sometimes also `test_real_cleanup_action_persists_and_is_independent`). It happens with and without the Qt test; 20 runs of `HEAD` were clean. Cause not found (@Tank).

### Gates

*   `bobp make test`: 763 passed, 1 skipped, 93% (before adding the D2 repro). `bobp make lint`: PASS.
*   With the D2 repro the suite has one expected failure until fixed.
