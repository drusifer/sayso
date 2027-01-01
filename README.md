# SaySo

A Qt Quick app with Material Dense controls for live dictation on Linux/GNOME.
It runs English speech-to-text locally on CPU via **TinyASR** (offline after a one-time
~34 MiB model download) or streams your microphone to your own **Kyutai**
speech-to-text server, entering words into the focused text field while you talk.

**No speech server required for fresh installs (Python `>=3.12`).** Fresh installs
default to **English (Local TinyASR)** with an explicit first-run model download;
existing setups with `stt.env` stay on **Remote Kyutai server**
([delayed-streams-modeling](https://github.com/kyutai-labs/delayed-streams-modeling))
with credentials untouched. You can switch between engines anytime in **Settings**.

## Install (Fedora, GNOME)

1. System packages:

   ```bash
   sudo dnf install python3-gobject ibus-libs pipx
   ```

2. SaySo. Linux text entry uses the system's IBus/GObject bindings, so the flag is required:

   ```bash
   pipx install sayso --system-site-packages
   pipx ensurepath   # then open a new terminal, if `sayso` is not found
   ```

3. Speech engine (optional server setup). Fresh installs default to **English (Local
   TinyASR)** — click **Download models (~34 MiB)** on first use (or press `d` in
   `sayso tui`). To use a **Remote Kyutai server** instead, choose it under
   **Settings** or put its address and key in `~/.config/sayso/stt.env` (`chmod 600`):

   ```bash
   STT_SERVER_URL=https://stt.example.org:8001
   STT_API_KEY=your-key
   ```

   Over `http://` neither the key nor your audio is encrypted; use it only on a network
   you trust.

4. Desktop entry and shortcut:

   ```bash
   sayso setup
   ```

   It installs the desktop entry and icon for your `sayso` command and
   binds **Super+Z**. Any other custom shortcut on Super+Z is replaced.

## Use

Click into a text field, press Super+Z and speak; press it again to stop. `sayso` opens
the window. Words are entered through SaySo's own IBus input method, which it switches on
while you dictate and switches off afterwards. See the
[user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md).

A terminal view of the same app is available with `sayso tui` (needs `pip install 'sayso[tui]'`); see the [user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#terminal-ui-optional).

## Windows (from source, early)

The source checkout includes shared Cleanup, Compare models, `prompt` and `fix`
workflows on Windows. Independent QA/security review and native acceptance remain
pending; this is not a claim about the published Linux release.

Install Python, Git, GNU Make and `bobp`, then use the native Windows Makefile:

```powershell
bobp make help
bobp make setup
bobp make run
```

Fresh installs without `stt.env` default to **English (Local TinyASR)** (click **Download
models (~34 MiB)** on first use), or choose **Remote Kyutai server** and enter your
server address and API key under **Settings**. Then click into a text field and
press **F9** to start or stop, or turn on **Hold to talk** and hold it. F9 is taken from
every app while SaySo runs. `venv\Scripts\sayso quit` closes it. Settings and the log are
in `%LOCALAPPDATA%\sayso`.

The Makefile uses `cmd.exe` on Windows and explicit, overridable tool paths. Its
default Python location is `%LOCALAPPDATA%\Python\pythoncore-3.14-64\python.exe`;
for another installation pass `SYSTEM_PY="C:/path/to/python.exe"`. Setup preserves
an existing venv interpreter. Task and mise are not build prerequisites. Windows
`bootstrap`, desktop install and release targets are unsupported. See
[SDLC](https://github.com/drusifer/sayso/blob/main/docs/SDLC.md) for prerequisites and `bobp make test-q ARGS="..."` for focused checks.

Limits:

- Output retains dictation independently of typing into another app, including when
  focus is unknown, missing or noneditable. A positively identified password field is
  the exception: its passage is withheld with an explicit status message and a failure
  sound once per suppression episode. Native typing
  still requires a safe target; secure/unavailable desktop detection stops capture.
  The latest retention change awaits independent review and native retry.
- Windows does not let SaySo type into apps that run as administrator.
- Windows types raw dictation via `SendInput` without an inline preview (Local TinyASR
  drafts appear in **Output text** and `sayso tui` only). Focused-field in-place
  replacement is enabled on source trial ([ADR-0025](https://github.com/drusifer/sayso/blob/main/docs/DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux),
  [v0.9.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.9.0.md)): for
  cleanup and `prompt`, SaySo removes its typed words with BackSpace and retypes (or
  pastes and restores the clipboard for newlines/tabs) — keep the cursor at the end
  when the app cannot report text before the cursor; for `fix`, SaySo edits a readable,
  writable plain-text UI Automation control's whole value when verified, else offers a
  correction from remembered dictation to copy and paste. Ordinary enablement beyond the
  source trial remains pending acceptance.
- Windows `win_amd64` / Python 3.14 install and runtime verification for Local TinyASR
  (`tinyasr==0.3.0` / `av==19.1.0`) and `SEC-014` password-field draft silence remain
  pending owner verification.
- There is no installer or Start menu entry yet.

## Upgrading

SaySo 1.0.0 contains one Qt app with **Local TinyASR** (offline CPU) and **Remote
Kyutai server**. It requires **Python `>=3.12`** (Python 3.11 users stay on `v0.9.0`).
Quit the old running app before installing or running desktop setup. From a checkout,
`make install` explicitly installs current source and runs `sayso setup`; source
`make run` does neither. Setup removes the obsolete SaySo D-Bus activation service and
rewrites the desktop shortcut/autostart commands. Existing `~/.config/sayso` settings
keep their formats and permissions, and existing `stt.env` setups stay on **Remote
Kyutai server** by default; no keys need to be re-entered. Qt's runtime adds roughly
400 MB to the environment, and `tinyasr` brings transitive `av` libraries on disk (not
loaded at startup).

The owner accepted the running Qt Quick appearance on 2026-12-14. Automated
core/offscreen checks and that visual acceptance do not certify every native typing,
hotkey, device-switching, screen-reader or upgrade/login case.

### From Nerd-Dock

SaySo is the new name of Nerd-Dock. Quit Nerd-Dock, install SaySo as above, then:

```bash
sayso setup
pipx uninstall nerd-dock
```

`sayso setup` removes the old desktop entry, icon and D-Bus service and moves Super+Z to
SaySo. Your settings are copied from `~/.config/nerd-dock` to `~/.config/sayso`; the old
folder is left as it was. See the
[user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#from-nerd-dock).

## Optional cleanup

The window has separate **Hold to talk** and **Cleanup** switches. Cleanup starts
off and remembers your choice. When enabled, words appear as a live inline preview
while you speak; after stopping, the chosen **Cleanup model** cleans up what you said
(or, if the dictation starts with the standalone word `prompt`, evaluates the rest as a
prompt) and the result is inserted once. Start with `fix` and say `fix OLD to NEW`: SaySo finds
the words closest to OLD in your text and replaces them where safely supported (on trial
per [ADR-0025](https://github.com/drusifer/sayso/blob/main/docs/DECISIONS.md#adr-0025-trial-in-place-replacement-on-windows-and-linux)
and Linux `SEC-011`) or gives you a corrected copy to paste. No model is asked for a `fix`.
Applications that cannot show the preview keep ordinary raw dictation, replacing in place
where eligible or offering the cleaned result/answer to copy from the window.

| Cleanup model | Needs |
|---|---|
| Codex (default) | signed-in `codex` CLI |
| Claude | signed-in `claude` CLI |
| Gemini | signed-in Antigravity CLI (`agy`) |
| Inkling | `TINKER_API_KEY` in `~/.config/sayso/tinker.env` |
| Best (Jev) | the checked models, plus `TYPESAFE_API_KEY` in `~/.config/sayso/typesafe.env` |
| First | the checked models |

**Best (Jev)** runs the checked models and lets TypeSafe's Jev pick the answer;
**First** uses whichever good answer comes back first.

Equal full-precision Jev scores prefer the earliest completed response, including
identical answers. Enabled comparisons keep local metadata-only timing/score history
with no automatic deletion; see [comparison history and text handling](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#text-handling).

**Where your text goes.** With Cleanup on, your transcript, your names list and (in
cleanup mode only — never for a prompt, and a `fix` sends nothing) any text box context go to the model providers
in use: the chosen model; every checked model with **Best (Jev)**, **First** or
**Compare models**. **Best (Jev)** also sends those and the candidate answers to
TypeSafe. See the [user guide](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#cleanup) for setup, controls,
[prompt commands](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#prompt-command),
[`fix`](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#fix-command) and
[text handling](https://github.com/drusifer/sayso/blob/main/docs/USER_GUIDE.md#text-handling).

Desktop sounds mark connection open, connection close, applied cleanup and failure.
From a source checkout, `bobp make run` runs the Qt source without installing it.
Linux first requests graceful release of known SaySo owners; Windows uses normal
startup ownership handling. `sayso quit` stops a current Qt instance.

## Develop

```bash
git clone https://github.com/drusifer/sayso.git
cd sayso
make install-system-deps   # OS packages (sudo, once)
make setup                 # project environment
make run                   # run Qt source; no installation
# make install             # explicit pipx installation + desktop setup when wanted
```

`make test`, `make lint`, `make format`. The tests need the system `gi` bindings but no display.

Release notes: [v1.0.0](https://github.com/drusifer/sayso/blob/main/docs/releases/1.0.0.md), [v0.9.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.9.0.md), [v0.8.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.8.0.md), [v0.7.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.7.0.md), [v0.6.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.6.0.md), [v0.5.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.5.0.md), [v0.4.0](https://github.com/drusifer/sayso/blob/main/docs/releases/0.4.0.md).

Licensed under [GPL-3.0](https://github.com/drusifer/sayso/blob/main/LICENSE) (GPL-3.0-only).
