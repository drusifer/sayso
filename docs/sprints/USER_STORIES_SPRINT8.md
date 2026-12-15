# Sprint 8 stories: Windows the same as Linux

Owner requirement (2026-12-14): "Windows must be the same as Linux (cleanup, compare,
prompt, fix, password handling)."

**Start point.** Dictation from source works in the code (F9, typed with SendInput), not yet
tried against a real server. Developer build works through `bobp make` (2026-12-14).

**Tags.** `[Windows]`: true only when the owner has seen it on Windows. `[Tests]`: proven by
automated tests. Linux behaviour must not change in any story.

**Inputs reused.** `USER_STORIES_SPRINT6.md` (STORY-SAYSO-19..26), `ARCH_SPRINT6.md`,
SEC-014, SEC-015.

## STORY-SAYSO-28: One place for platform differences (M)
As a maintainer, I want Linux and Windows differences in one module each, so that a feature
is written once.
- [Tests] Shared code picks the platform in one place; no other `if WINDOWS` outside `system/`.
- [Tests] Linux imports no `sayso.win`; Windows imports no `gi`.
- [Tests] The Windows test run is green, with each Linux-only test skipped and saying why.

## STORY-SAYSO-29: Password boxes (M)
As a user, I want words spoken into a password box not to be kept.
- [Tests] Words are kept only if Windows says "not a password box" before and after typing.
  A "yes" or no answer means typed but not kept.
- [Tests] The window says why, telling "password box" apart from "could not tell".
- [Windows] Browser, Windows sign-in style and desktop app password boxes keep nothing.

## STORY-SAYSO-30: Words are never typed late (S)
- [Tests] After the mic stops, a word is not typed into a different window; nor after a lock,
  nor more than 5 s after it arrived.
- [Tests, Windows] Locking the screen turns the mic off.

## STORY-SAYSO-31: Cleanup and compare (L)
- [Tests] Cleanup, the model choice, Compare models, First and Best (Jev) behave as in
  `USER_GUIDE.md`, for each model whose CLI or key is present on the machine.
- [Tests] A missing CLI or key is named in the window; the others still work.
- [Tests] Cancel, timeout and Quit leave no child process running.
- [Windows] A cleaned passage replaces or follows the dictated words as agreed in the design.

## STORY-SAYSO-32: `prompt` (S)
- [Tests, Windows] Saying `prompt ...` gives the same result and safeguards as on Linux.

## STORY-SAYSO-33: `fix` (L)
- [Tests, Windows] `fix OLD to NEW` corrects the text as on Linux, or offers it to paste.
- [Tests] No key that removes text is sent unless the box is confirmed to end with the words
  SaySo typed. Otherwise nothing is removed.
- Removal stays off until the owner accepts a stated Windows risk, as for SEC-011.

## STORY-SAYSO-34: Install like Linux (M)
- [Windows] One command installs SaySo, adds a Start menu entry and starts it at sign-in.
- [Windows] Upgrading keeps settings.

## Order
28, 29, 30, 31, 32, 33, 34.

## Out of scope
macOS; a signed installer; new features Linux does not have.

## Open questions for the owner
1. Which models must work on Windows? Claude Code is on this PC; `codex` and `agy` are not.
2. Is `fix` allowed to delete typed text on Windows, subject to a risk statement you accept?
3. Is "install from source or pipx" enough for STORY-SAYSO-34?
