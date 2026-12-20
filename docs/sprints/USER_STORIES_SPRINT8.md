# Sprint 8 stories: Windows the same as Linux

Owner requirement (2026-12-14): "Windows must be the same as Linux (cleanup, compare,
prompt, fix, password handling)."

The [December 20 source trial](../DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux)
supersedes the copy-only replacement design and the rule that mic-off revokes Windows delivery.
Use the trial record for current behavior and the scope of owner approval.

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
- [Windows] A cleaned passage replaces or follows the dictated words when safely supported, or offers explicit copy recovery as agreed in the design.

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
1. Resolved 2026-12-18: all shared models must work when their CLI or key is available. Local executable discovery found Claude, Codex and agy; this does not verify authentication.
2. Is `fix` allowed to delete typed text on Windows, subject to a risk statement you accept?
3. Is "install from source or pipx" enough for STORY-SAYSO-34?

## Architecture delta — WIN-4 (2026-12-18)

**Status:** Proposed; Smith usability and Switch privacy/process design gates pending.
**Author:** Morpheus. **Scope:** SAYSO-28..33; source Windows parity. Owner now requires
all shared models when available. Installer remains separate; Windows destructive replacement
still requires its own risk acceptance. These decisions resolve question 1 and defer 2–3.

### 1. Overview

Keep the accepted Qt UI, controller, cleanup, comparison and deterministic fix behavior once.
Replace Windows' reduced runtime with native adapters into that composition. Windows supports
the same workflows with explicit copy recovery where safe in-place replacement is unavailable.
This does not claim identical insertion capability or native acceptance before owner checks.

### 2. Boundaries

The shared core owns session state and all model/command decisions. Windows owns UI Automation,
SendInput, desktop lock state and process jobs. Focused applications and UIA providers are
untrusted and may disappear or hang. STT and cleanup providers retain existing network and key
boundaries; no credentials are created and no real provider call is part of automated tests.

**Owner boundary clarification (2026-12-18): platform-specific logic belongs at the edges,
not inside shared features.** Composition/startup selects and injects native implementations.
Shared cleanup, dictation, providers and UI must not import WINDOWS, native host modules or
OS-flavored policy flags. They invoke semantic operations and handle their outcomes. Moving
`if WINDOWS` behind a boolean named `tracks_passages` does not complete this boundary if it
still makes shared code choose a platform's lifecycle. Domain state such as privacy, passage
validity and replacement outcome remains shared; native policy producing that state stays at
the edge. Constants such as the shortcut label are injected presentation data.

### 3. Components and minimum host contract

| Component | Responsibility and contract |
|---|---|
| `system/host.py` | Select Linux or Windows host once; do not import the other platform. |
| `linux/host.py`, `win/host.py` | Supply native text entry, replacement and talk-mode wiring; prepare/guard startup and desktop preferences. Existing native modules remain implementations. |
| `runtime.py` | One assembly of all cleaners, model switches, First/Best, comparison, CleanupMode, Dictation and shared services. Delete superseded `win/runtime.py`/NoCleaner composition when cut over. |
| Shared UI/controller | Consume injected shortcut label and semantic outcomes. No host imports or platform suppression; preserve accepted layout. |
| `system/procio.py` and native process helpers | One provider spawn/terminate boundary; bounded pipes remain shared. Linux process groups and Windows owned jobs implement teardown. |

Host functions should mirror current consumers: `create_text_entry()`,
`create_replacer(entry)`, `create_talk_mode(dictation)`, `prepare_environment()`,
`guard_owner()`, `desktop_preferences()` and config-migration/setup hooks used by main.
Inject the shortcut label and presentation data at composition. Use functions/module
attributes, no host class hierarchy, plugin registry or event bus. Existing generic system
adapters for filesystem/IPC remain responsible for their own OS mechanics; move desktop
policy branches out of shared runtime/UI. Every exposed member needs a present caller.
The shared runtime accepts the selected adapters; the startup composition root owns selection.
Do not let feature modules reach back into a globally selected host to discover their platform.

### 4. Critical flows

1. Start creates a passage even with cleanup disabled on Windows. Its token binds the focused
   control identity and foreground owner, and records validity and sticky sensitivity.
2. Each chunk is checked for age (maximum 5 seconds since arrival), valid token, same target
   and unlocked desktop before SendInput. A changed/unknown target or expired chunk is dropped.
   Recheck after asynchronous UIA work; never queue text for later focus restoration.
3. Retain words only with an explicit not-password result before and after delivery. Password
   or unknown privacy suppresses Output, memory, comparison, model requests and copy actions.
   Distinguish password from inability to determine privacy in user-facing status.
4. Stop invalidates Windows insertion before draining queued/final words. Lock invalidates
   before stopping the microphone. Linux's established release/drain semantics remain unchanged
   through native implementations of uniform lifecycle operations. The core always announces
   start, input-stop and completion; the adapter decides what those mean for its native input
   mechanism. A start operation may receive semantic preview intent (cleanup on/off), but
   the core must not branch on Windows lifecycle flags. Input-stop is announced before drain;
   the Linux edge preserves its existing final-word behavior while Windows revokes delivery.
5. Shared cleanup/compare/prompt produce existing results and recovery. Windows does not append
   a second corrected passage or delete the original when safe replacement is unavailable.
6. Shared `fix OLD to NEW` uses retained dictation through BoxMemory and existing fix_match.
   Windows uses NoReplacement and existing copy-correction recovery. Token `landed` accurately
   records spoken command text so recovery can tell the user to remove it as well.

### 5. Native and provider contracts

UIA returns a primitive snapshot: focused control identity plus password/not-password/unknown;
do not read field contents merely to classify privacy. COM objects remain on their owning
thread. A bounded worker/call design must fail closed without blocking microphone stop or
creating one immortal thread per timeout. Identity unavailability is not permission to type.
Once sensitive or abandoned, a token never becomes eligible again. Clear BoxMemory on focus
change, typing disturbance, lock and shutdown; never present stale memory as confirmed box text.

No automatic Windows field mutation is enabled in this increment: `replace_passage` refuses
and NoReplacement handles fixes. Future replacement needs current identity, confirmed text
suffix/selection/caret, protected-field checks and separate owner risk acceptance. UIA privacy
support alone cannot establish those conditions.

All CLI launches use fixed argv and stdin for user text, with no shell interpolation. Resolve
Windows CLI wrappers deliberately; unavailable or unsupported launch forms give actionable
provider errors. Before a child can create descendants, put it under an owned Windows job
configured to terminate its members on closure, or fail the launch closed. Cancel, timeout,
overflow and Quit terminate only that owned tree and reap handles/readers with deadlines.
Do not use image-name kills or claim parent-only `process.kill()` meets this contract.
Linux preserves its existing process-group behavior. Apply this boundary to Agy, Claude and
Codex launches, retaining their existing protocols, limits and missing-provider explanations.

### 6. Failures and acceptance

| Failure or scenario | Required evidence |
|---|---|
| UIA unknown/password/exception/timeout; focus within one window changes | Synthetic tests prove no retention/model/copy leak and no misdirected input; unknown differs visibly from password. |
| Stop, lock, stale queue or late callback | No new typing; lock stops capture; old tokens cannot revive; main-thread control remains responsive. |
| Missing model/key, cancel or hung descendant | Other models remain usable; named setup guidance; bounded owned-tree cleanup including inherited pipes. |
| Cleanup, compare, First, Best, prompt and fix | Real shared core with fake providers exercises result/choice/recovery and private/stale guards on Windows adapters. |
| Platform cutover | Fresh import tests exclude gi/Linux desktop imports on Windows and win imports on Linux; shared disabled-cleanup behavior retained. |
| Native acceptance | Owner checks actual focused apps/password fields, lock, F9, model setup and recovery; tests alone never close these claims. |

Use existing affected test suites plus narrowly added contracts through `bobp make test ARGS`;
run applicable lint and one integration pass after integration changes warrant it. Fixtures
must block real microphone, clipboard, SendInput, provider calls and desktop settings changes.
WIN-3 safety gates precede WIN-5; WIN-5 composition/provider gates precede WIN-6 flow integration;
WIN-7 maps the final evidence. Canonical progress and owners remain solely in root task.md.

### 7. Build impact

No new language/package manager/runtime pin. Existing Qt and Windows comtypes supply UIA/native
integration. Shared cleanup SDK dependency markers must include Windows when runtime composition
is enabled; verify declared packages and imports. Tank owns WIN-2's owner-requested direct
multi-OS Makefile and SDLC, including preserving the existing interpreter/environment.

### 8. Decisions and trade-offs

The module host seam removes duplicated composition without wrapping every OS primitive.
Copy recovery preserves safe `fix` usefulness while the separate destructive-replacement gate
is unresolved. Job ownership is required because a CLI may spawn descendants holding pipes;
parent-only termination is inadequate. Existing shared core and accepted Qt architecture are
retained; no new standalone ADR is needed for these bounded extensions. Remaining limitations
must be stated as such, not described as completed native or in-place parity.
