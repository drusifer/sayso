# Phase 2b architecture/DRY review

2026-12-10, Morpheus. **APPROVE** after Trin UAT-P2B-01..06 synthetic PASS and
Switch's final Phase 2b security clear. `rubric LOOP_IMPL: TFIRST=S VERIF=S MODUL=S REGRESS=S BUDGET=S`.

`system/paths.py` owns the existing config namespace/XDG policy once; runtime and settings/model
consumers import it. Config lookups create no directories or writes. Existing writers/format/mode
rules remain; basename rejection now explicitly includes empty/dot/dotdot. Former-name/legacy
credential migration remains a separate one-time startup/setup concern, not command/help work.

One private QLockFile/QLocalServer channel owns instances and commands. Toolkit-free protocol and
CLI routing sit below Qt socket/activation bindings. Linux runtime directory ownership/mode,
canonical path and lstat resource checks reject unsafe/planted resources without shared-tmp
fallback. Only the lock holder can remove a validated dead endpoint; no forced live-owner kill.
Protocol has four fixed verbs, one dispatch/connection, 2048-byte frame, show-only 1024-byte
opaque token, eight retained clients and 500 ms read/drain bounds. Client reply is exact/bounded,
with one shared one-second deadline and fixed safe diagnostics. Pure parser/path and thin socket
tests exercise independent boundaries; no duplicated per-OS command rules were added.

CLI help/invalid commands precede Qt/config migration. Explicit no-owner commands spawn a fixed
background argv then deliver once; no-owner quit never spawns. Startup contention forwards to the
lock winner. Read/write/reply ambiguity raises without replaying a possibly delivered toggle.
ACK means accepted for handling, not successful mic capture. App commands pass shared controller/
Dictation/TalkMode checks; scoped activation token is restored and never placed in shell/log/argv.
Qt startup lock acquisition and teardown use this channel; the read-only old-installed-owner
query remains a refusal guard, not a second command service. No GTK/fallback/old-owner shutdown.

Evidence reviewed without rerun: full 808 passed/1 skipped, 92%, 15.12 s; later token-validation
red/fix 38 pass; QA basename red/fix plus adversarial socket/path/CLI batch 54 pass and final lint
pass. Separate runs, no invented updated full total. Switch secrets scan 304 commits/no leaks;
existing dependency-audit limitation SEC-007 remains open. All endpoint tests use private temp
resources and fake/mocked native app composition. No new live/app/config/install action here.

No blocker. P13/P29/CLI are accepted for source/synthetic scope; actual second-launch focus,
desktop/hardware behavior, settings/compare/recovery/meter UI and final Linux adapter placement
remain pending. Phase 3 must consolidate process I/O and inject cleanup/replacer seams once,
preserving H5/H6 and SEC-011/012/013; no second word handler or duplicate process loops.
