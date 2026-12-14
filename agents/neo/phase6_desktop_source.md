# Phase 6.1 desktop source handoff

Built 2026-12-11. Source preparation only: nothing was installed or configured on the owner desktop.

QA follow-up (11:41): Trin's default-guard regression caught setup missing a current
Qt owner. `instance.owner_present` now validates the same private resources without
creating/acquiring/removing locks; any existing lock conservatively refuses setup,
including a possibly stale lock. Without a lock it probes an existing socket for
100 ms, sends zero bytes and aborts; live/stale endpoints remain untouched. The
default setup guard checks this before the old read-only bus guard and any writes.
Private helper/default-setup cases: **25 passed, 0.61 s**.

Trin also caught installed `sayso toggle` spawning a module child and losing its
installed-login identity. Shared `launch.installed_entry` now validates the console
file/executable once for launcher, runtime and desktop setup. Installed background
children retain `[installed_entry, --background]`; genuine checkout launches retain
the Python module argv and never adopt an installed login callback. Her installed
case failed before the fix; no real child was launched. Final affected launch,
owner, setup, upgrade, talk and composition cases: **48 passed, 0.77 s**; final lint
**PASS, 11:41:45**. No unchanged full 888-test repeat or active commands/edits.

- Moved GNOME setup/shortcut code to `sayso/linux/desktop_setup.py` and `shortcut.py`, without compatibility re-exports. Main's explicit `setup` routes there; normal/source app launch does not run setup.
- Setup validates/quotes the installed executable and performs the bounded read-only old-owner guard before config migration, file writes or gsettings. A running conflicting owner is reported/refused; no shutdown/action bridge is added.
- Desktop entry/icon are written for Qt. Removed `DBusActivatable` and the packaged D-Bus activation service; explicit setup removes the old copied service. Other application/config files remain untouched, including settings content and modes.
- GNOME shortcut uses quoted installed executable + fixed `toggle`. Saved hold mode leaves that toggle binding empty and writes quoted executable + `--background` for login; toggle mode removes that login entry. Repeated setup is safe; other conflicting shortcut names/commands are still printed.
- `TalkMode` gets toggle-key/login callbacks from runtime. Source invocation gets no installed-login callback. One shared `saved_hold` reader owns the saved format; the Linux desktop port owns autostart file generation. Existing portal/refusal/shutdown rules remain.
- Hardened executable text against CR/tab/NUL/control characters after red tests, preserving quoting, percent/newline/metacharacter refusal. Commands use fixed argv; no shell or legacy activation command remains.

Evidence:

- Test-first Linux module/upgrade failures; unsafe CR/tab/NUL cases red before guard fix.
- Affected desktop/setup/shortcut/talk/migration/main suite: **47 passed, 0.83 s**. Private HOME/XDG fixtures, fake gsettings/bus guards only. Includes refusal before migration, repeated upgrade, config content/0600 preservation, hold/login/shortcut, executable quoting and package-data absence of service.
- `bobp make lint`: **PASS**, 11:33:51. New/touched setup/shortcut functions A/B complexity. Source scan has no old root imports, gapplication/StartServiceByName/service-launch strings; `git diff --check` clean.
- `bobp make test ARGS='-q --durations=10'`: **888 passed, 1 skipped, 17 subtests, 18.36 s**.

No active commands/source edits remain. Tank owns 6.2 tooling/package-fixture proof and SDLC; Oracle has completed 6.3 user docs against this source. Parent routes the phase gates once those rows are ready. O6 actual upgrade/login/desktop acceptance remains unverified and owner-requested; there is no GTK fallback.

Phase 7 still audits remaining root Linux IBus/portal/restoration modules and moves the unrun Windows trial out of the package, with the final retained-coverage/wheel map. This handoff does not claim that audit is complete.
