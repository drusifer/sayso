# SaySo — SDLC

How this project is built, tested, changed and released — the source of truth for change
management across the whole project. **Owned by Tank**; to change anything here,
ask `@Tank *devops sdlc <what and why>` — the mechanism and this document change together.

## 1. Toolchain

| | Python (app) |
|---|---|
| Runtime version | OS interpreter (`python3`, `requires-python >=3.11` in `pyproject.toml`); not pinned in mise (see section 9) |
| Manifest | `pyproject.toml` |
| Lockfile | None — runtime dependencies and dev tools use lower bounds, with upper caps only where section 4 says; the app is installed via pipx on user machines |
| Package manager | `pip` in a venv created with `--system-site-packages` |
| Local environment | `venv/` (gitignored) |

Other required tools: `task` 3 and `gitleaks` 8 — pinned in `mise.toml`, installed by `mise install`.
OS packages (not installable by mise): `python3-gobject ibus-libs git curl pipx` —
installed by `make install-system-deps`.
`make` itself must already be present (`sudo dnf install make`).

### Windows (parked)

Development, tests and releases currently use Fedora. No Windows app/install workflow
has been delivered; the earlier plan proposed Python 3.13 and pipx without make/mise/Task.
The Windows trial lives outside the app in `spikes/windows_trial/`; reusable native
APIs stay in `sayso/win/`. Windows app work is parked until
the owner's Windows PC. `comtypes` is installed only on Windows, and the Cleanup packages (`openai`,
`typesafe-sdk`) are left out there. Install steps are in section 2; what no gate covers is
in section 9.

### Shared desktop app (Sprint 6 parity)

The source entry is the one production Qt Quick Controls Material app. The owner's
2026-12-12 instruction replaces Qt Widgets directly and removes the visual spike;
there is no parallel demo, fake preview or maintained Widgets shell. Python retains
the accepted presentation/core/services boundary; QML renders stock Material controls.
The owner's 2026-12-10 correction removes
GTK support, compatibility bridges and maintained fallback; source cleanup does not
wait for adoption. Ordinary application startup never shuts down an existing installed
app implicitly. The explicitly requested
development `run` target gracefully releases known SaySo owners before launching source.
The manifest
declares `PySide6-Essentials` and `PySide6-Addons` (`>=6.8,<7`), `desktop-notifier`
(`>=6,<7`) and `platformdirs` (`>=4,<5`) as shared runtime dependencies. Addons supplies
QtMultimedia for microphone capture and sounds; `sounddevice` is removed. The existing
Linux `gi`/IBus bindings stay for native text entry and hotkeys. Startup also imports
Gio/GLib and the Pango 1.0 typelib. `sayso/linux/startup.py` reads GNOME's font/accent
settings without writing them; `sayso/ui/app.py` applies their family/size/style and
accent to Quick Material, normalizing font weight for the accepted regular-text UX.
If the GNOME schema/settings are unavailable, it keeps Qt's font/accent defaults.
This uses no Gtk/Adw bindings or GTK application shell. The current Makefile lists
`python3-gobject`/`ibus-libs`; `check-system-deps` checks IBus only, so it is not proof
that the required Pango typelib is available on a fresh OS (see section 9).
Pulse command tools are not required; the neutral Qt services replace their discovery
and playback calls in slice Q. The build change is accepted with that source cutover.
Qt adds roughly 400 MB to the installed environment. These dependencies do not start
devices or services during setup. Production rendering uses Quick Material while shared
core/services remain; source and native checks are tracked in
`task.md`, not supplied by a second shell or visual demo.

**Mechanism approved by Tank under the owner's 2026-12-10 delegation (section 6):**
the source-only `run` target and this SDLC update. The dependency
changes follow the existing section 4 process. Approval covers implementation and safe
automated verification; actual launch/install/device checks remain owner actions.

### Optional cleanup runtime

Ordinary dictation needs none of this. Each cleanup model is usable only when the owner
has set up its provider; `setup`, `install-tools` and SaySo install no CLI and create
no sign-in or key.

| Model | Needs from the owner |
|---|---|
| Codex (default) | installed, signed-in `codex` CLI |
| Claude | installed, signed-in `claude` CLI |
| Gemini | installed, signed-in Antigravity CLI (`agy`) |
| Inkling | `TINKER_API_KEY`, in the environment or `~/.config/sayso/tinker.env` |
| Best (Jev) | the checked models above, plus `TYPESAFE_API_KEY`, in the environment or `~/.config/sayso/typesafe.env` |
| First | the checked models above |

The `openai` client (Inkling, via Tinker) and `typesafe-sdk` (Jev) are ordinary runtime
dependencies in `pyproject.toml`, so `setup` and `install` always install them. Keep
authentication and key files outside the repository, mode 600; never copy them in or
reuse the STT API key. What each choice sends, and to whom, is described in
`docs/USER_GUIDE.md`; provider-side retention is outside SaySo's control.

The `agy` adapter was checked against **agy 1.5.22** (`agy --version`), using its ACP
server protocol and fresh session/model configuration controls. A newer binary must be
checked against the adapter's real-binary contract before claiming compatibility.
One background `agy acp` process is prepared with an empty session; each passage gets a
fresh session, and after 32 sessions the server is replaced. Its CLI state lives in an
owned mode-0700 temporary `~/.gemini/sayso-cleanup-*` namespace, removed best effort
on retirement and Quit; a crash or failed removal can leave it behind. Other CLI history,
settings and credentials are untouched.

Capture and sound playback use QtMultimedia. GNOME's installed sound files can be used
as optional cue data; missing files/player leave dictation functional. No `paplay`,
`parec`, `arecord` or `pactl` command dependency is supported by the Qt runtime.

Tests use fakes for every provider. The one real-model probe is opt-in
(`NERD_DOCK_LIVE_AGY=1`) and skipped by default.

Source acceptance uses offscreen Qt and synthetic native IBus/core contracts through
the existing test target. No GTK widgets, compatibility shell tests or GTK display setup
belong to current acceptance. Retained behavior mapping distinguishes built Qt contracts
from pending native owner checks. Source acceptance requires no running-app restart or installation.

## 2. Setup

From a clean checkout:

```sh
make bootstrap            # OS packages (sudo), then mise + task + gitleaks
make setup
make test
```

`make bootstrap` runs `install-system-deps` then `install-tools`; either can be run alone.
`install-tools` runs the official installer from <https://mise.run> if `mise` is missing.
Tests run without a display; running the app needs a desktop session.

`make setup` installs the shared desktop dependencies listed in section 1 into the
project venv. Linux package installs also pull them. No app installation or desktop
setup occurs in `make setup`.

### Linux Qt delivery and upgrade

`bobp make install` is an explicit installed-app action: it installs the package with
pipx and calls the installed `sayso setup`. Desktop setup installs the Qt desktop entry
and icon, binds Super+Z to the fixed Qt command, and updates hold-mode login startup.
It removes obsolete SaySo/Nerd-Dock activation files during this requested upgrade;
the Qt package does not install a GApplication D-Bus activation service or invoke
`gapplication`/`gdbus` to control an old shell. No GTK rollback shell is supported.

Setup checks for a conflicting running app using a bounded read-only ownership query.
If one exists it refuses and asks the owner to quit it; no implicit activation, shutdown
or process kill is part of ordinary application startup or upgrade. The development
`run` target has its own explicitly requested graceful-release step (section 3).
Repeating setup preserves config
formats and deliberate hold preference. Source-only `run` never invokes this
desktop installation. Actual upgrade/login/native acceptance remains owner check O6.
Fake upgrade/config preservation and package-content evidence is recorded with Phase 6;
these source checks do not claim an installed upgrade has run.

### Windows install (without make)

Planned, from `docs/sprints/ARCH_SPRINT6.md` section 7. **Never run on Windows**, and
`sayso` does not yet run there: `sayso/win/` contains reusable text-entry/key APIs only;
the unshipped trial and its guide are in `spikes/windows_trial/`.

```sh
winget install -e --id Python.Python.3.13 --scope user
py -m pip install --user pipx
py -m pipx ensurepath          # then open a new terminal
py -m pipx install C:\path\to\sayso
sayso setup                    # adds the Start menu entry (not built yet)
```

Remove: delete the Start menu entry, `pipx uninstall sayso`, delete `%LOCALAPPDATA%\sayso`.

## 3. Make targets

The Makefile is a forwarding shim to `Taskfile.yml`; agents run `bobp make <target>`.
`ARGS="..."` is passed through to `test` (for example `make test ARGS="-k stream"`).
Named files select only those files: `bobp make test ARGS='-q tests/test_controller.py'`.
The test task relies on pytest's `testpaths = ["tests"]` for default discovery, rather
than unconditionally adding `tests/` beside explicit file arguments. For routing checks,
use `ARGS='--collect-only -q --no-cov tests/test_controller.py'` without executing tests.

| Target | Runs | Notes |
|---|---|---|
| `bootstrap` | `install-system-deps` then `install-tools` | Makefile; one-time setup |
| `install-tools` | installs mise if missing, then `mise trust` / `install` / `reshim` | Makefile; user-level, no sudo |
| `install-system-deps` | `sudo dnf install ...` | In the Makefile, not Task: must work before `task` exists. Only target using sudo |
| `setup` | venv + `pip install -e .[dev]` | checksum-cached on `pyproject.toml` |
| `install` | `pipx install . --system-site-packages --force`, plus hooks and installed `sayso setup` | Linux runtime needs `gi`/IBus and Pango; current preflight checks IBus only; explicit installed-app action; setup refuses a running conflicting app |
| `install-shortcut` | binds Super+Z to the Qt `sayso toggle` command | explicit shortcut action; desktop setup in `install` also binds it |
| `install-hooks` | sets `core.hooksPath` to `.githooks` | gitleaks pre-commit |
| `run` | `setup`, `python -m sayso.linux.dev_run`, then `python -m sayso.main` | production app only; bounded graceful release of known SaySo owners before source launch; no activation, force kill, install or desktop setup |
| `test` | pytest with coverage | `ARGS` passes through; Qt always offscreen (`tests/conftest.py`); core/native tests use synthetic contracts |
| `lint` | ruff, radon, vulture, bandit, pylint duplicate-code | all must pass |
| `format` | ruff format + fix | |
| `security-scan` | gitleaks git-aware scan | |
| `security-scan-secrets` | `gitleaks detect --source .` | the current component of `security-scan`; no dependency advisory scan |
| `package` | `pip wheel --no-deps --wheel-dir build/package .` | inspection wheel only; pip isolates the declared setuptools build dependency, never installs the app/runtime dependencies; run in a fresh scratch copy for clean package proof |
| `release` | tests, clean app/manifest check, version tag/push, GitHub Release | user-requested release only; publishing workflow follows section 7 |
| `clean` / `distclean` | remove caches and builds / also `venv/` | |
| `help` | lists tasks | |

Standard targets deliberately absent: `build` — the package is installed with pipx from source and
the inspection-only `package` target supplies wheel-content proof; release artifact building
remains in the existing PyPI release workflow.

`run` prepares the venv, then asks current Qt or a known installed
SaySo owner to quit gracefully, wait for release, and launch checkout Qt only on success.
This dev-run-only helper does not activate an absent app, force-kill a process, install
the checkout or rewrite desktop files/shortcuts/autostart. A bounded refusal or timeout
aborts before Qt launch. Ordinary application startup and `sayso setup` remain conservative.
The owner explicitly requested this development restart behavior after a hidden installed
`--gapplication-service` process blocked `make run` on 2026-12-11. Actual `run` is a live
desktop action; automated checks use fakes/offscreen Qt. Explicit install/setup is separate.

Vulture also reads the single parked caller `spikes/windows_trial/trial.py` so it can
recognize usage of the retained Windows native API. This is static analysis input only;
the probe is excluded from the app package and is never imported by production code.
Its existing decorator option recognizes the exact `@Slot`/`@Property` Qt public
boundary, whose callers are QML/C++. Any remaining snapshot-field/native-override
annotation names its actual caller locally; unused application members are removed.
There is no generated whitelist, QML analysis tool or blanket method exclusion.
Ruff's `external = ["V"]` preserves those precise Vulture annotations during formatting;
it does not disable unused-code checks or add an ignore pattern.

`material-preview` and the old `preview` alias are removed. `make run` is the production
application launch; it uses the existing PySide6 Quick/Controls/Material dependencies.
Production QML lives in `sayso/ui/qml/` and is shipped as `sayso.ui` package data
(`qml/*.qml`), alongside Python adapters without a second implementation or demo build.
The CLI exposes `show`, `toggle`, `hold-to-talk`, `quit`, `setup` and `--background`.
With no verb, `sayso` defaults to `show` unless `--background` is supplied. Command
acceptance does not certify microphone state.

## 4. Dependencies

- **Add:** edit `[project].dependencies` (runtime) or `[project.optional-dependencies].dev` in `pyproject.toml`, then `make setup`.
- **Upgrade / remove:** edit the bound, run `make setup`; the venv is rebuilt by `make distclean && make setup` when in doubt.
- **Dev-only tools:** `[project.optional-dependencies].dev`.
- **Platform packages:** a Windows-only package takes the marker `sys_platform == 'win32'`; one
  Windows does not use takes `sys_platform != 'win32'`. The Windows packages and `typesafe-sdk`
  also carry an upper bound (SEC-007). A Windows package that tests on Linux need is listed
  again under `dev` without the marker when needed. Qt is shared runtime now, so is
  declared once in runtime dependencies, not duplicated in `dev`.
- **Packages shipped:** `[tool.setuptools].packages` is an explicit list; a new subpackage
  must be added to it or the install leaves it out.
- **QML resources:** `[tool.setuptools.package-data]."sayso.ui"` includes `qml/*.qml`
  for the production Main, Settings and DiffView components; no spike resources ship.
- **Commit afterwards:** `pyproject.toml`.
- **Who:** Neo adds and bumps dependencies. A new package manager, language, runtime pin or OS package is a mechanism change — Tank's.

## 5. Quality gates

| Gate | Target | Required before |
|---|---|---|
| Tests | `make test` | every handoff to Trin; sprint close |
| Static analysis | `make lint` | every handoff to Trin; sprint close |
| Secret scan | `make security-scan` | sprint close; staged changes on every commit (hook) |

## 6. Change management

Where another document, skill or habit disagrees with this one, this one wins — report it to Tank.

### Change classes

| Class | Examples | Proposed by | Approved by | Must pass | Recorded in |
|---|---|---|---|---|---|
| Routine | feature, fix, refactor, docs, dependency per section 4 | anyone / Cypher story | Morpheus review | section 5 gates | `agents/CHAT.md`, commit |
| Mechanism | toolchain, `Taskfile.yml`, `Makefile`, gates, this document | anyone, via `@Tank *devops sdlc` | Tank for routine build changes under delegated authority; Tank + user for material scope/toolchain/release commitments | from-clean rebuild + section 5 | this file, `agents/CHAT.md` |
| Release / deploy | version bump and source tag, new pipx install (section 7) | user | user | section 5 | release notes, commit, tag |
| Emergency | hotfix outside a sprint | user | user, may be after the fact | `make test` at minimum | `agents/CHAT.md`, reviewed at next sprint close |

### Flow

1. **Request** — user message or Cypher story in `agents/CHAT.md`.
2. **Branch** — work happens on `main` unless the user asks for a branch.
3. **Implement** — through `make` targets only; tests accompany behavior changes.
4. **Gate** — section 5 gates pass locally before handoff.
5. **Review** — Trin tests, Morpheus reviews; Switch reviews anything touching subprocess, sockets or secrets.
6. **Integrate** — agents commit and push only when the user asks.
7. **Record** — `agents/CHAT.md`, and `docs/` when behavior changes.

### Rules

- **Standing build delegation (2026-12-10):** the owner instructed "don't stop to ask
  about trivial changes. tank can revew". Tank reviews and approves routine build and
  SDLC changes within the authorized scope without another owner prompt. This includes
  Sprint 6's shared dependencies and source-launch targets. Live launches, installed-app
  changes, releases, commits and pushes retain their explicit owner gates. GTK removal
  from source is explicitly authorized and does not await a switch/adoption decision.
- Never commit secrets, `venv/`, `.task/` or API keys (`~/.config/sayso/stt.env`, its legacy `~/.config/pi-patch/stt.env` source and cleanup keys in section 1 stay outside the repo).
- **Rollback:** `git revert` the change; for the installed app, `make install` from the reverted tree.
- **Changing this document:** only Tank edits it; every edit updates the Last verified line.

## 7. Versioning and release

- **Version lives in:** `pyproject.toml` (`[project].version`) and `sayso/__init__.py` (`__version__`); they must match.
- **Artifact:** the `sayso` package on PyPI, built from the tag `v<version>`.

The user decides to release.

1. Set the new version in both files, commit and push.
2. Run `make release`: tests, tag, push, GitHub Release.
3. Approve the `pypi` environment in GitHub Actions.

## 8. CI / deploy

`.github/workflows/release.yml` builds and publishes to PyPI when a GitHub Release is
published (trusted publishing, no token). It runs no tests; `make release` does.

## 9. Known deviations

- **Windows behaviour is not verified by any gate:** tests run on Linux with fakes in place
  of Win32, UI Automation and the microphone, and there is no Windows CI. A passing gate says
  nothing about whether it works on Windows; that is known only from the owner's try.
- **Windows installs without `make`:** the steps in section 2 are run by hand, and nothing
  locks what they resolve to.
- **No pinned Python in mise and no uv:** the venv must see the OS `gi` bindings (`python3-gobject` is not on PyPI-buildable terms without GTK dev headers), so it uses the OS interpreter with `--system-site-packages`, and pip rather than uv.
- **`sudo` in `install-system-deps`:** OS packages cannot come from mise. It is a user-run, pre-Task Makefile target.
- **Unverified:** a clean `mise install` flow and a fresh OS bootstrap (`fedora-toolbox-45`
  has no `mise`; the shim there finds the system `go-task` and `~/.local/bin/gitleaks`).
- **Native appearance preflight gap:** startup requires Pango 1.0 through `gi`, but
  `check-system-deps` currently checks IBus only. The declared OS-package recipe is
  unchanged; a fresh minimal-system Pango prerequisite check has not been performed.
- **`setup` is not isolated from user site-packages:** `--system-site-packages` (needed
  for `gi`) also exposes `~/.local/lib/python3.*/site-packages`, and pip treats packages
  there as already installed, so the venv and possibly the pipx install can run code that
  neither of them installed. To check that `pyproject.toml` is complete, rebuild a copy of
  the tree with `PYTHONNOUSERSITE=1 make setup test lint`.
- **Complexity is report-only:** `radon cc` in `lint` prints grades but never fails.
- **Native acceptance is not exhaustive:** the owner accepted the December 14 font,
  spacing and label geometry and exercised dictation/comparison; captured logs show
  cleanup applied. This does not certify every O1–O6 focus/typing/clipboard/accessibility/
  login/upgrade scenario. Offscreen tests establish source contracts, not full desktop parity.
  Retired GTK tests and their locked-screen workaround are historical evidence only.
- **Python dependencies are neither locked nor audited**, and `security-scan` reads git
  history only (SEC-007, `agents/switch/findings/`).
- **bobp distclean capture gap:** `distclean` removes `build/build.out` as intended
  along with the venv; the bobp wrapper then raises `FileNotFoundError` while
  tailing that deleted log. Verify the venv was removed and run `setup` separately.
  Sprint 2 confirmed cleanup, fresh setup, tests, lint and secrets gate afterward.

## 10. Conformance check

Run by Tank at sprint close (`*devops sdlc-check`):

1. `make distclean && make setup && make test && make lint` passes.
2. Every third-party import is declared in `pyproject.toml`; nothing was installed by hand.
3. Every target in section 3 exists in `Taskfile.yml` (or the Makefile for the bootstrap targets) and does what the table says.
4. No doc or script tells people to bypass `make` or install outside `venv/`, apart from
   the Windows install steps (section 2), where there is no `make`.
5. `mise.toml` pins `task` and `gitleaks`; `.task/` and `venv/` are gitignored.
6. This sprint's changes followed section 6.
7. Development-launch dry-run routes `run` sequentially through the bounded
   graceful-release helper then `sayso.main`, with no install or force kill. Ordinary
   startup still refuses conflicting owners. Real launch is checked only at owner request.

---
Historical package evidence, **2026-12-12 snapshot only**: scratch
`PYTHONNOUSERSITE=1 bobp make package` passed for
`/tmp/sayso-material-final.2UB34P/build/package/sayso-0.7.0-py3-none-any.whl`
(135600 bytes/89 entries), SHA256
`63321176ec351cfb0cbc6fb51aa2dd08b2f1e90d321ecf8e4ac77d39b0e9a134`.
Its 78 Python modules and three QML components matched that day's source, with desktop/SVG
data and no retired Widgets/preview/spike/test/service files. Setuptools's QML namespace
warning did not prevent those data files from being included. That wheel predates the
accepted native-font/spacing/label corrections and **does not match current source**.
The 892-test/lint evidence from that migration likewise remains dated evidence, not a
new run against `a67db2f`.

*Last verified: 2026-12-14 by Tank, documentation-only inspection against `a67db2f`:
Makefile, Taskfile, manifest, CLI/composition, native Gio/Pango preference reads and release
workflow checked. Current owner visual/dictation evidence and remaining O1–O6 limits are
distinguished above. No builds, tests, package refresh, app actions or toolchain changes
were performed in this grooming pass; this is not a fresh-environment conformance run.*
