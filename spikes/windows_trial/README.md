# Parked Windows typing trial

A small program that types one fixed line while you hold or tap a key. It tells us whether
SaySo can type safely into your Windows apps before the rest is built. It uses no
microphone, server or network, writes no report file, and reads only its own keys (and,
after each run, whether Ctrl, Alt, Shift or the Windows logo key is still down).

**It has never run on Windows.** Anything that differs from this page is a useful finding.

## Start it

1. Open **Terminal** the ordinary way (not "as administrator") and run:

   ```
   winget install -e --id Python.Python.3.13 --scope user
   ```

2. **Close that terminal and open a new one**, so it can find Python.
3. Copy the project into `C:\sayso-trial`, leaving out `venv`, `.git` and `build`.
   The folder must contain both `sayso\__init__.py` and
   `spikes\windows_trial\trial.py`. The probe uses only Python's standard library
   and the reusable `sayso.win` key/native helpers; it is not part of the installed app.
4. In the new terminal:

   ```
   cd C:\sayso-trial
   py -m spikes.windows_trial.trial
   ```

   Run from the folder containing both `sayso` and `spikes`.

   If `py` is not found, use this in its place:

   ```
   & "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -m spikes.windows_trial.trial
   ```

**While it runs, F9, Pause and Ctrl+Alt+Space do not work in any other app.** Press Ctrl+C
in its window, or close the window, to give them back.

To try a newer copy later: stop the trial, replace the project copy, start it again.
The live Windows result is still pending. Delete this parked probe after recording
that result and before implementing Windows talk-mode behavior.

The preserved synthetic tests run from the project root with
`py -m unittest spikes.windows_trial.test_trial`. They do not exercise real Windows
input; running the probe itself is still an owner action.

## Try it

Try each key in each of these four places:

- Notepad
- a text box in your web browser
- your code editor, in a new empty `.txt` file
- a **second** terminal window (not the one running the trial)

Use an empty or throwaway document, and stay in that window until the trial says the
sample finished.

Click where you want the text, then do all three:

- **Short hold:** hold the key for about two seconds and let go. Words appear one at a
  time, starting half a second after you press, and stop when you let go. What was typed
  should match the start of the line.
- **Long hold:** hold the key for about six seconds. The whole line is typed, once.
- **Tap:** press and let go quickly. The whole line is typed once. Press again to end the
  run (pressing while it is still typing stops it).

After a tap, the run stays open until you press one of the three keys. That press only
ends it, whichever key it is: press again to start the next run.

The trial prints the line it is typing when it starts. It ends with a grinning-face emoji
and `done.`; your terminal may show the emoji as a box, so judge that in Notepad. A code
editor may add closing brackets or quotes of its own, and Notepad may correct spelling:
say if you see either.

On a laptop F9 may need the Fn key, and there may be no Pause key. If so, say that and
skip it. If the trial says it could not take a key, copy that line too.

## What to send back

1. **Everything the trial printed.** Press Ctrl+C first, then select the text and copy it.
2. Your Windows version (run `winver`), keyboard layout, and laptop or desktop.
3. This table. "Exact" means the text matches the line the trial printed; for a short
   hold, that it matches the start of the line, as far as it got.

| Key | Where | Short hold: exact so far? | Long hold: whole line? | Tap: exact? | Menu, shortcut or stray characters? | Short hold: did typing stop when you let go? | Ctrl, Alt or Shift stuck afterwards? |
|---|---|---|---|---|---|---|---|
| F9 | Notepad | | | | | | |
| F9 | Browser | | | | | | |
| F9 | Code editor | | | | | | |
| F9 | Terminal | | | | | | |
| Pause | Notepad | | | | | | |
| Pause | Browser | | | | | | |
| Pause | Code editor | | | | | | |
| Pause | Terminal | | | | | | |
| Ctrl+Alt+Space | Notepad | | | | | | |
| Ctrl+Alt+Space | Browser | | | | | | |
| Ctrl+Alt+Space | Code editor | | | | | | |
| Ctrl+Alt+Space | Terminal | | | | | | |

Things worth saying if you see them:

- The trial says `release noticed after` a time much shorter than you held the key.
- Pause behaves like a tap however long you hold it (some keyboards do this).
- Anything in `modifiers still down afterwards` while you are not touching the keyboard.

Optional: try one key in an administrator terminal. Nothing is expected to appear there.

## Remove it

Delete `C:\sayso-trial`. To remove Python too: `winget uninstall Python.Python.3.13`.
