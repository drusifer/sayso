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
Setup preserves an existing venv interpreter (currently Python 3.15.3 on Linux,
Python 3.14 on Windows), even if ambient Python differs. New Windows venvs are
isolated; Linux venvs use `--system-site-packages` for OS gi bindings. Runtime
requires Python `>=3.12` (raised from `>=3.11` in Sprint 9 for `tinyasr>=0.3,<0.4`;
Python 3.11 users remain on `v0.9.0`). No dependency lockfile or advisory audit
is supplied.

Local CPU speech recognition uses `tinyasr>=0.3,<0.4` as a core dependency
(pre-1.0 cap per `SEC-007`). Prebuilt `cp312-abi3` CPU wheels exist for
`manylinux_2_28_x86_64`, `win_amd64`, and `macosx_14_0_arm64` — no Rust compiler,
Cargo, or system FFmpeg binary is required. Licenses: `tinyasr` is
`GPL-3.0-or-later` (compatible with SaySo `GPL-3.0-only`); upstream TinyASR Rust
core and models are `Apache-2.0` (training data attributed primarily to ESPnet
YODAS v3, CC BY 3.0 per `NOTICE.md`); Silero VAD is `MIT`; bundled Rust crates
(`pyo3`, `libc`, `once_cell`) are `MIT`. Transitive dependency `av>=19.0.2,<20`
(`av==19.1.0`, `BSD-3-Clause` bindings) ships bundled FFmpeg shared libraries
(including `libx264`/`libx265`) inside `av.libs/` (~29.6 MB wheel, ~106.8 MiB
installed) even though SaySo only uses live streaming; `sayso.tiny_asr_stream`
imports `tinyasr` lazily inside `_open_model()`, so `av` is not loaded at
startup or module import, though `import tinyasr` eagerly loads `tinyasr._audio`
and `av` on first Local dictation (`SEC-024`). `platformdirs>=4,<5` is already a
direct SaySo dependency. Model weights are not bundled in git or the
wheel; explicit user download stores SHA-256-verified `.gz` files (~33.7 MiB /
35,337,796 bytes compressed) in `platformdirs.user_cache_dir("sayso",
appauthor=False) / "tinyasr"` (`~/.cache/sayso/tinyasr` on Linux, mode `0o700`
POSIX).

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
Local TinyASR models are never bundled in git or the wheel and are fetched only
on explicit user action; `tinyasr>=0.3,<0.4` is upper-bounded per `SEC-007`.
Never commit credentials, venvs or private configuration. Tests use fakes.

## Quality gates and change management

Tests and lint precede QA handoff; secret scan precedes sprint close and commits.
Radon complexity is report-only. Pre-existing security-tooling gaps remain open
outside Sprint 9 scope (not modified without owner authorization):
`.githooks/pre-commit` uses legacy `gitleaks protect --staged --redact` without
`--ignore-gitleaks-allow`; `security-scan-secrets` runs `gitleaks detect
--source .` (committed history only, no `--ignore-gitleaks-allow`); no
`security-scan-sast` target (`bandit` runs in `lint` without `--ignore-nosec`);
and no `pip-audit` target or lockfile (`SEC-007`). Trin owns verification,
Morpheus architecture review, Switch subprocess/socket/secret security review.
Mouse owns task.md.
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
- Dependencies are unlocked and not audited (`SEC-007`); pre-existing gitleaks
  hook/`security-scan-secrets`, missing `security-scan-sast`, and missing
  `pip-audit` gaps remain triaged out of Sprint 9 scope unless authorized.
- Windows `win_amd64` / Python 3.14 install and runtime verification of
  `tinyasr==0.3.0` and `av==19.1.0` are pending owner verification on Windows.
- `tinyasr==0.3.0` pulls `av==19.1.0` (~29.6 MB wheel / ~106.8 MiB installed,
  bundling FFmpeg including `libx264`/`libx265`) for unused `Model.transcribe()`;
  architectures without published `cp312-abi3` wheels (e.g., Linux/Windows arm64)
  are outside the verified target matrix.
- `[tool.ruff] target-version = "py310"` lags `requires-python = ">=3.12"`
  (unchanged in Sprint 9 Phase 0).
- Existing Linux `venv/` carries stale `sayso-0.8.0.dist-info` and
  `sayso-0.9.0.dist-info` alongside `sayso-1.0.0.dist-info` (pip printed
  `Successfully installed ... sayso-0.8.0` after `Found existing installation:
  sayso 1.0.0`; `import sayso` resolves to repo `1.0.0`). Disposable clean-copy
  `bobp make setup` (2026-12-31) installed cleanly with no stale metadata.
- `rich` (imported by `sayso/tui/{app,render}.py`, transitive of
  `textual>=8,<9`) and `shiboken6` (imported by `sayso/system/qt_focus.py`,
  transitive of `PySide6-Essentials`) are used directly without direct entries
  in `pyproject.toml`.
- Custom tool locations require explicit overrides. Help lists Linux targets on
  Windows too, but invoking them returns an unsupported-platform error.
- Clean fresh-environment bootstrap and Linux execution were not performed for
  WIN-2; existing-environment setup is narrower evidence.

At sprint close Tank checks manifest/import correspondence, target behavior,
clean setup and gates, hooks, package contents and documentation consistency.
Do not destroy a working environment solely for startup or rerun unchanged tests.

Last verified: 2027-01-01, SaySo 1.0.0 release (REL-1.0.0) by Tank — PASS
(Linux Python 3.15.3, `main`, includes Sprint 9 plus `FIX-S9-1`, `FIX-S9-2`,
`REF-S9-1`, and `REF-S9-2`). `bobp make clean` + `bobp make package` produced
`sayso-1.0.0-py3-none-any.whl` (`856362` bytes, `123` entries, SHA-256
`4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f`,
`Requires-Python: >=3.12`, zero model weights/binaries/`spikes/`/`tests/`).
`bobp make test-q`: `1231 passed, 5 skipped, 19 subtests passed in 46.18s`.
`bobp make lint`: PASS (`ruff` clean, `198` files formatted, `0` Bandit
findings, pylint duplicate-code `10.00/10`). `bobp make release`: PASS
(`1231 passed, 5 skipped`, `91%` coverage, `gitleaks` `425` commits / `0` leaks,
tag `v1.0.0` at `c86181c`, GitHub Actions run `53094939223` published `1.0.0`
to PyPI). Known stale `sayso-0.8.0.dist-info` / `sayso-0.9.0.dist-info` pip
quirk in the existing Linux `venv/` was also observed during auto-setup
(clean-copy setup has no stale metadata). Windows `win_amd64` / Python 3.14
install and runtime remain pending owner verification; pre-existing
gitleaks/`security-scan-sast`/`pip-audit` gaps (`SEC-007`) remain open.
