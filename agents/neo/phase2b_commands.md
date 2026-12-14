# Phase 2b — shared paths, instance and commands

Neo, 2026-12-10. Built; Trin/Switch/Morpheus gates and O2 desktop checks pending.

## One path policy

`system/paths.py` uses platformdirs for the existing `sayso` configuration namespace and
respects XDG. Runtime/model/rules/names/server/talk-mode paths import this policy rather than
duplicate literals or GLib lookup. Config lookup creates no directories or files; existing
formats and private writers are unchanged. Linux defaults remain `~/.config/sayso`. Legacy
credential and former-name migration rules are retained independently; ordinary command/help
clients do not invoke migration. App startup and explicit setup still perform the one-time copy.

Linux IPC requires an absolute, user-owned private XDG runtime base and private `sayso` child.
Missing/relative/insecure/symlinked bases are rejected; there is no shared `/tmp` fallback.
Only the server creates its runtime child, mode0700. Config paths and runtime sockets are
separate concerns. Native Windows/macOS behavior is not claimed by these Linux tests.

## One channel

`system/instance.py` uses a long-lived QLockFile (stale time0) and UserAccess QLocalServer.
Socket/lock planted symlinks, hardlinks, wrong file types and unsafe permissions/ownership are
rejected. Only the lock holder may remove a validated dead socket, after a bounded live probe.
Live endpoints and live process locks are never forcefully removed. Qt handles dead-process
lock recovery; no manual removeStaleLockFile/old-owner shutdown operation is used.

The toolkit-free protocol is a single UTF-8 JSON line, version1 and exact keys, with only
`show`, `toggle`, `hold-to-talk`, `quit`. Frames are capped at2048 bytes; show-only opaque tokens
at1024 UTF-8 bytes, with no NUL. Duplicate keys, extra fields, wrong types, repeated frames,
malformed/partial/oversized input are rejected. Each connection dispatches at most once.

At most8 connections are retained. Read buffers are bounded; partial reads and reply drain have
500ms deadlines. Client connect/write/reply share one1-second deadline and16-byte reply cap.
Reply is only `ok` or `refused`, meaning accepted/refused for handling, never confirmed mic-on.
Request text, tokens and callback diagnostics are not logged or returned. New channel functions
are Radon B-or-better.

## CLI and composition

`sayso`/`show` shows the existing app. Without an owner, a plain launch runs the one Qt app;
explicit show/toggle/hold starts a background service then sends the requested command once.
No-owner quit succeeds without launching. `--background` starts hidden. Startup races forward
to the lock winner with a bounded wait. Timeout after possible delivery is never retried,
preventing duplicate toggles. Child spawn/exit/startup timeout and command refusal are nonzero,
with fixed safe diagnostics. Help/invalid verbs parse before GUI/config use.

App commands use the existing controller/Dictation/TalkMode guards. Hold mode cannot start the
mic via toggle; missing config cannot activate input or capture. Show tokens are handed unchanged
to Qt's activation request through a scoped XDG token environment value, then restored; never
shell/argv/log data. Actual window raising remains O2 desktop verification.

The source still performs the read-only installed-owner D-Bus check after acquiring its neutral
lock; it refuses a conflicting installed app without activating/stopping it. No legacy Gio action
bridge or GTK fallback exists. Setup/upgrade shortcut migration remains Phase6. Main and runtime
now use the neutral channel; resources and endpoint/lock release share the Qt teardown path.

## Evidence

- TDD red for paths/protocol, then21 pure checks passed. Private Qt socket integration covered
  live roundtrip, lock contention, dead-process lock recovery, dead versus live endpoints,
  planted symlink/regular-file refusal, max8 clients, repeated/idle frames and response timeout.
- Initial roundtrip used a Python thread calling Qt blocking APIs and stalled the same-process
  Qt test loop. A real separate client process, matching CLI use, proved the channel roundtrip;
  no timeout/framing behavior was weakened.
- Affected paths/protocol/channel/CLI/race/core-guard checks: **59 passed in0.92s**.
- `bobp make test ARGS='-q --durations=10'`: **808 passed,1 skipped,17 subtests**,92% coverage,
  **15.12s**. No GTK tests or live device calls.
- A final readthrough found absent-owner lookup skipped token validation before startup. New
  red test demonstrated it; frame validation now runs before endpoint lookup. Affected protocol,
  CLI and channel checks **38 passed in0.72s** afterward; unchanged full suite not repeated.
- Final `bobp make lint`: **PASS22:14:46**; diff check clean. Source scan finds no duplicated
  `~/.config/sayso`/GLib config path or GTK/old-owner shutdown compatibility code.

All sockets/locks were in private temporary directories. No real microphone, playback,
notification, desktop window, owner config/input method, model, install, commit or push action.

## Next

QA follow-up (22:18): Trin added basename rejection tests and found `config_file('')` and
`config_file('..')` accepted. Existing callers use hardcoded names; this is bounded internal
API hardening, not a demonstrated attacker-input route. Explicit empty/dot/dotdot rejection
was added after the red tests. QA affected paths/channel/protocol/CLI batch **54 passed in0.91s**;
final lint **PASS22:18:01**, diff check clean. No full808 baseline repeated. Trin's additional
malformed-response socket cases use isolated responder processes and pass independently.

Trin verifies H1/H3/H6, especially hostile frames/path safety/owner races and CLI error semantics;
Switch then Morpheus review the final snapshot. Desktop second-launch focus, speech service,
headset and notifications remain O1/O2 checks. Existing Phase4/5 UI gaps and three narrowly
annotated deferred UI methods are unchanged.
