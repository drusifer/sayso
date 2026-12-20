# SaySo SDLC

Owned by Tank. This is the source of truth for build, test and release mechanisms.

## Toolchain

The owner requested BobProtocol's native multi-OS Makefile approach on 2026-12-18.
`bobp make <target>` now invokes recipes directly: Windows uses
`%SystemRoot%/System32/cmd.exe`; POSIX uses `/bin/sh`. Taskfile forwarding and
the Git-shell/8.3 workaround are removed. Obsolete `mise.toml` is removed;
existing installed tools remain untouched. No Python package-manager migration was made.

Tools have explicit paths, overridable with make variables. Windows defaults:
`SYSTEM_PY=%LOCALAPPDATA%/Python/pythoncore-3.14-64/python.exe`,
`GIT=%ProgramFiles%/Git/cmd/git.exe`,
`GITLEAKS=%LOCALAPPDATA%/mise/installs/gitleaks/8/gitleaks.exe`.
Linux defaults: `/usr/bin/python3`, `/usr/bin/git`, `/usr/bin/gh`, and
`~/.local/bin/gitleaks` / `~/.local/bin/pipx`. Set `SYSTEM_PY`, `GIT`,
`GITLEAKS`, `GH`, or `PIPX` for another installation. Paths are quoted.
GNU make and bobp must already be installed. Tools are not installed implicitly.

Python dependencies live in `pyproject.toml`; pip installs into `venv/`.
Setup preserves an existing venv interpreter (currently Python 3.14 on Windows),
even if ambient Python differs. New Windows venvs are isolated; Linux venvs use
`--system-site-packages` for OS gi bindings. Runtime requires Python >=3.11.
No dependency lockfile or advisory audit is supplied.

The one production frontend is Qt Quick Controls Material, backed by the shared
core/services. PySide6 Essentials/Addons provide UI and QtMultimedia; platformdirs
and desktop-notifier supply shared services. Linux additionally needs Gio/GLib,
IBus and Pango typelibs through system gi. Windows uses comtypes/native APIs.
Preserve accepted system fonts, regular weight and December 14 layout. No GTK or
Widgets fallback is maintained.

## Setup

Install the tools above, then run `bobp make help` and `bobp make setup`.
For another Python installation, use `bobp make setup SYSTEM_PY=<absolute-path>`.
Linux `bootstrap` explicitly installs Fedora OS dependencies (sudo dnf), then
prepares the environment. Windows `bootstrap` is an unsupported-platform stub;
use setup after installing prerequisites. `install-tools` reports prerequisites
rather than installing another orchestration layer.

`bobp make run` launches source. Windows leaves existing-owner handling to normal
startup; Linux first runs the bounded graceful legacy/Qt owner-release helper.
Neither force-kills processes nor installs desktop integration. Ordinary startup
remains conservative. Microphone/provider/typing acceptance is an owner check.

Linux `install` explicitly installs with pipx and runs installed `sayso setup`;
`install-shortcut` explicitly changes the GNOME binding. Windows desktop install,
shortcut, OS-package bootstrap and release targets fail clearly. No Windows
installer is delivered by this change.

## Targets

| Target | Behavior |
|---|---|
| help | List target descriptions without setup |
| setup | Reuse/create venv and pip install editable dev dependencies when manifest/Makefile changes |
| test | pytest with coverage; ARGS selects files/options |
| test-q | quiet pytest; ARGS selects files/options |
| lint | ruff check/format check, radon, vulture, bandit, pylint duplication |
| lint-duplicates | focused pylint duplicate-code check; isolated Python prevents project venv from shadowing checker module discovery |
| format | ruff format and fixes |
| run | shared main; Linux graceful owner release first |
| package | inspection wheel via pip wheel --no-deps |
| install-hooks | check gitleaks, configure core.hooksPath |
| security-scan / security-scan-secrets | git-aware gitleaks scan |
| clean | remove output/cache paths, preserve venv and active build/build.out |
| distclean | also remove immediate project-child venv |
| install / install-shortcut | Linux explicit installed desktop operations |
| bootstrap / install-system-deps | Linux explicit native prerequisite setup |
| release | Linux tests/lint/secret scan, main/clean app/remote-head/new-tag checks, tag/push/GitHub release |

All commands are captured through bobp. Serialize commands sharing build/build.out;
never rename the active log. Use targeted tests after changes, not startup baselines.
No generic build target: package supplies wheel inspection.

## Dependencies

Neo owns manifest dependencies; Tank owns mechanism changes. Add dependencies in
pyproject.toml then run setup. Explicit setuptools package lists and QML package-data
must include new shipped modules/resources. Keep platform markers accurate.
Cleanup providers require owner-managed CLI authentication or private API keys;
setup does not sign in, install provider CLIs or contact providers with text.
Never commit credentials, venvs or private configuration. Tests use fakes.

## Quality gates and change management

Tests and lint precede QA handoff; secret scan precedes sprint close and commits.
Radon complexity is report-only. Trin owns verification, Morpheus architecture
review, Switch subprocess/socket/secret security review. Mouse owns task.md.
Tank may approve routine mechanism changes under the standing owner delegation;
material scope/release changes require owner authority. Work stays on main unless
requested otherwise. Commit/push/install/release require applicable owner instruction.
Rollback uses git revert; installed rollback requires explicit reinstall.

## Release and CI

Version must match pyproject.toml and sayso/__init__.py. Owner authorizes release;
release creates the version tag and GitHub release after tests. The existing
`.github/workflows/release.yml` publishes using PyPI trusted publishing and its
environment approval. It does not itself run tests. Never reuse immutable tags.

## Known gaps and conformance

- Windows native microphone/provider/focus/password/lock acceptance is separate
  from synthetic unit tests. No Windows CI or installer acceptance is claimed.
- Linux system-site venv can expose user packages; clean-isolation checks must
  account for gi. Install now checks both IBus and Pango declarations; fresh native
  execution of that preflight remains unverified on this Windows host.
- Dependencies are unlocked and not audited by the git secret scanner.
- Custom tool locations require explicit overrides. Help lists Linux targets on
  Windows too, but invoking them returns an unsupported-platform error.
- Clean fresh-environment bootstrap and Linux execution were not performed for
  WIN-2; existing-environment setup is narrower evidence.

At sprint close Tank checks manifest/import correspondence, target behavior,
clean setup and gates, hooks, package contents and documentation consistency.
Do not destroy a working environment solely for startup or rerun unchanged tests.

Last verified: 2026-12-18, WIN-2 by Tank. Native cmd `bobp make help` and
`bobp make setup` passed; setup installed editable source into the existing Python
3.14 venv. Windows source launch awaits application readiness. Linux gi setup and
graceful-release recipes retained by inspection, not executed on this host.
