# Sprint 6 User Stories: SaySo on Windows

*   **Branch**: `main` (per `docs/SDLC.md`; commits, pushes, installs and releases remain the owner's decision)
*   **Source**: Owner's requests, 2026-12-09 and 2026-12-10, quoted below; Smith's `*user review` of the Qt look prototype (`spikes/qt_look/`)
*   **Tier**: Tier 1 (Major). A second platform, new dependencies, a global key listener and typed input into other applications. Needs Smith Gate 1, Morpheus architecture, Smith Gate 2 and Switch design gate.
*   **Status**: Revised after Smith's Gate 1 reject (2026-12-10), awaiting re-review

> "what would it take for sayso to run on windows and macos?" / "ideally we should look for platform neutral packages that support what we need" / "Windows support try Qt" / "first do it on linux so i can see if I like the look" / after the prototype: "needs work but looks fine" / "continue sprint"

## Goal

A person on Windows can talk and see their words typed into the app they are working in, starting and stopping with a key or by holding it. SaySo's window there looks like the prototype the owner saw, with its known faults fixed. Linux users notice no change. The riskiest question, whether typing works while a key is held on Windows, can be tried by the owner before the rest is built on it.

## Assumptions made for the owner

All are reversible. None is the owner's decision yet.

1. **The new window is for Windows only** this sprint. Linux keeps its current window, input method and behaviour.
2. **The owner can try builds on a Windows machine.** Unverified. Nothing in the team's environment can run Windows. (Open question 1.)
3. **"Needs work" means Smith's findings** on the prototype: STORY-SAYSO-24.
4. **The first Windows version is dictation only.** Cleanup, `prompt`, `fix`, Compare models and the model choice are deferred. (Open question 2.)
5. **macOS is not in this sprint,** and no choice made here should rule it out.
6. **The key chosen for Windows is not Super+Z** (Win+Z opens Snap Layouts on Windows 11). One fixed key is picked after STORY-SAYSO-19; it cannot be changed in the app.
7. **Closing the window quits,** as on Linux. Minimising keeps SaySo listening for the key. There is no tray icon.

## How each criterion is proven

*   **[Here]**: automated tests on Linux with fakes, or the Windows window run offscreen. It says nothing about how Windows behaves.
*   **[Windows]**: only the owner, on a Windows machine. **Unverified until the owner reports it.**
*   **[Both]**: the logic is tested here and the real behaviour is tried on Windows.

The sprint may close with [Windows] criteria still untried, but then it is reported as "built, not verified on Windows", never as Windows support.

Stories are in build order, riskiest first.

---

## STORY-SAYSO-19: Try typing and the hold key on Windows early `@Switch` `@Tank`

**Dependency:** none. Needs no speech server, key or microphone.

**As the** owner,
**I want** a small trial program that types a sample line while I press or hold a key,
**so that** I learn before the rest is built whether Windows dictation will be safe in my apps.

### Acceptance Criteria

1. One written set of steps takes a Windows machine from nothing installed to the trial running. **[Windows]**
2. The trial offers at least two candidate keys, none of them Win+Z. Holding a key types a fixed sample (capitals, punctuation, accented letters, a curly quote) into the focused field a word at a time until release. Pressing and releasing starts it, and pressing again stops it. **[Both]**
3. The owner tries it in Notepad, a browser text box, a code editor and a terminal, and reports for each key and app: whether the text arrived exactly, whether any shortcut or menu was triggered, whether release was noticed, and whether a modifier stayed stuck. **[Windows]**
4. The trial acts only on its own keys. It stores, logs and sends no other key and uses no network. `@Switch` **[Here]**
5. Quitting the trial leaves no key held or taken. If a key cannot be taken, the trial says which. **[Both]**
6. The result picks the default key and says whether hold-to-talk can type words as they arrive. Both are recorded here. If it cannot type safely while the key is held, the owner is asked whether to type everything on release instead. **[Windows]**

---

## STORY-SAYSO-20: Dictate into the app I am using

**Dependency:** STORY-SAYSO-19 for the key. The server address and key may come from the settings file until STORY-SAYSO-23.

**As a** person on Windows with a speech server,
**I want** to start and stop the microphone and have my words typed where my cursor is,
**so that** I can write by talking.

### Acceptance Criteria

1. With a server set up, the window's Start button and the key each turn the microphone on, and again off, also when another app has focus. The on-screen hint names the key chosen for Windows, both when pressing toggles and when holding talks. After Start, the hint also says to click where you want to type. **[Both]**
2. While the microphone is on, each word is typed into the focused field as it arrives, in order, with the spacing Linux gives, including words that arrive just after stopping. **[Both]**
3. SaySo types only the words: it never presses Enter, Tab or a shortcut. **[Here]**
4. While SaySo's own window has focus, nothing is typed. The words still appear in **Output text**. **[Both]**
5. The window shows mic on, mic off, connecting and not connected, the microphone's name and a level that moves when I speak, as on Linux. **[Both]**
6. With no server set up, a rejected key, an unreachable server, no microphone, or microphone access turned off in Windows, the window names the problem and what to do, a failure sound plays, and it never reads "Mic on" while words are not reaching the server. **[Both]**
7. Sounds mark connection open, connection closed and failure, using sounds already on Windows. A missing or failed sound does not affect dictation. **[Both]**
8. **Output text** shows the current dictation and can be copied. It is held in memory only. **[Here]**
9. Windows does not let an ordinary app type into a window running as administrator. There, SaySo says the words could not be typed and, because its window may be hidden behind that one, plays the failure sound once per dictation. Words that could not be typed stay in **Output text** unless the box is known to be a password box (`@Switch` to confirm at the design gate). The guide states the limit. **[Windows]**
10. Controls for features SaySo does not have on Windows are not shown. Dictation that starts with `prompt` or `fix` is typed as spoken, and no text is sent to any cleanup model or Jev. **[Here]**

---

## STORY-SAYSO-21: Hold the key to talk

**Dependency:** STORY-SAYSO-19 result and STORY-SAYSO-20. Without a result it is built to type words as they arrive and stays unverified.

**As a** person who dictates short bursts,
**I want** to hold the key while I speak and let go to stop,
**so that** the microphone is never left open by mistake.

### Acceptance Criteria

1. **Hold to talk** is a remembered switch in the window. With it on, holding the key turns the microphone on and releasing it turns it off, and the hint names the key chosen for Windows. **[Both]**
2. Releasing before the connection is ready leaves the microphone off. **[Here]**
3. Words typed while the key is held trigger no shortcut or menu in the apps tried in STORY-SAYSO-19. **[Windows]**
4. On screen lock or switch of user, SaySo turns the microphone off by itself. For any other missed release (such as an administrator window in front), releasing or pressing the key again, or pressing Stop, closes it. **[Both]**
5. If the key cannot be taken, SaySo says so and falls back to press-to-toggle, so the Start button is shown and works. **[Both]**

---

## STORY-SAYSO-22: What I say into a password box is not kept `@Switch`

**Dependency:** STORY-SAYSO-20.

**As a** person who sometimes dictates while a password box has focus,
**I want** SaySo to keep no copy of those words,
**so that** they do not sit in its window for someone else to read or copy.

### Acceptance Criteria

1. In a password box in a browser and in a Windows sign-in style dialog, words are typed but never appear in **Output text** or can be copied from SaySo. **[Both]**
2. If any part of a dictation went into a password box, that part is not kept, even after focus moves elsewhere. **[Here]**
3. If the password-box check fails, words typed into that box are treated as password words and not kept. Words that could not be typed stay in **Output text** unless the box is known to be a password box (STORY-SAYSO-20, criterion 9). `@Switch` to confirm at the design gate. **[Here]**
4. Dictated text is never logged, in any box. The server key is never logged or shown in an error. **[Here]**
5. Whenever words are not kept, the window says so. **[Both]**
6. The Windows guide says that the audio still goes to the speech server in a password box, and that apps which do not tell Windows a box is a password box are not detected. **[Here]**

---

## STORY-SAYSO-23: Set up my server in Settings `@Switch`

**Dependency:** STORY-SAYSO-20.

**As a** person installing SaySo on Windows,
**I want** to enter my server's address and API key in the window,
**so that** I never have to find or edit a file.

### Acceptance Criteria

1. **Settings** shows the server address and API key, with the key hidden unless I ask to see it. Saving takes effect the next time I talk. **[Here]**
2. A bad address or a key with spaces is refused with a message naming the box, and nothing is saved. **[Here]**
3. Settings and choices are kept in the usual per-user place on Windows, survive restart, and cannot be read by another standard user of the computer. `@Switch` **[Both]**
4. An `http://` address is accepted, and the guide says that neither key nor audio is encrypted over it. **[Here]**
5. Settings shows nothing for models, rules or names on Windows. **[Here]**

---

## STORY-SAYSO-24: A window that works with a keyboard and a screen reader

**Dependency:** STORY-SAYSO-20 and 23.

**As a** Windows user, including one who uses the keyboard or a screen reader,
**I want** SaySo's window to behave like other Windows apps,
**so that** I can operate it and read it without guessing.

### Acceptance Criteria

1. Every control can be reached and operated with the keyboard, in the order seen, and the focused one has a visible ring, including Start, the switches and the close button of every window. **[Both]**
2. Every control, box and switch has a name a screen reader can announce, and mic and connection state are text, not only icon or colour. **[Here]** for the names; Narrator **[Windows]**
3. Text has at least 4.5:1 contrast, and focus rings and control outlines at least 3:1, in light and dark. **[Here]**
4. In **Settings**, Enter never closes the window with an edit unsaved, and Esc never discards an edit without telling me. **[Here]**
5. The window uses the Windows title bar, with minimise, maximise and close. Close quits SaySo. **[Both]**
6. Widening or maximising does not stretch the controls beyond a readable width. **[Here]**
7. The window follows the Windows light or dark setting and accent colour. **[Windows]**
8. Icons and fonts are present on a plain Windows machine: no blank icons or missing characters, and nothing is read from Linux system folders. **[Both]**
9. The window opens fully on screen on a 1366 by 768 display and stays usable, scrolling if needed, at 150% and 200% scaling. **[Windows]**
10. Layout and styling follow the styled screenshots in `spikes/qt_look/screenshots/`, with the Windows title bar in place of the drawn one. Where they differ, the criteria above and STORY-SAYSO-20, criterion 10, take precedence. **[Both]**

---

## STORY-SAYSO-25: Install and start it like a Windows app `@Tank` `@Switch`

**Dependency:** STORY-SAYSO-20.

**As a** person on Windows,
**I want** to install SaySo with a few documented steps and start it from the Start menu,
**so that** I can use it every day.

### Acceptance Criteria

1. The guide's Windows steps install SaySo on a machine without it and add a Start menu entry. No Linux package is needed and no administrator rights are needed for SaySo itself. `@Tank` **[Windows]**
2. Starting it from the Start menu opens the window with no console window. **[Windows]**
3. Starting it while it is running brings up the running window instead of a second one. **[Both]**
4. Quit releases the key and the microphone at once. **[Both]**
5. If SaySo cannot start, it shows a message saying why rather than doing nothing. **[Both]**
6. The guide says how to remove it and where the settings are. **[Here]**
7. Every new dependency is declared, installed only where it is needed, and reviewed. `@Switch` `@Tank` **[Here]**

---

## STORY-SAYSO-26: Nothing changes for Linux users `@Tank`

**Dependency:** none. Checked at every phase, not only at the end.

**As a** person who uses SaySo on Linux today,
**I want** it to look, install and behave as before,
**so that** Windows support costs me nothing.

### Acceptance Criteria

1. The existing tests and `make lint` pass, and no existing test is removed or weakened to make them. **[Here]**
2. Installing on Linux needs no new runtime dependency, and nothing of the Windows window is loaded. Tools needed only to test it here are development dependencies. `@Tank` **[Here]**
3. Super+Z, hold-to-talk, Cleanup, `prompt`, `fix`, Settings and existing settings files work as before. **[Here]** by tests; no agent probes the owner's apps.

---

## Out of Scope

Deferred, in likely order:

- Cleanup, `prompt`, `fix`, Compare models, First, Best (Jev), the cleanup model choice, and the names and rules settings on Windows. The command-line model adapters do not run on Windows as written.
- A preview in the target field, and replacing text there, on Windows. Both would need a Windows input method.
- A tray icon, running with the window closed, start at login, and Windows notifications. A problem while minimised is signalled by the failure sound and shown when the window is opened.
- Changing the key in the app.
- Typing into administrator windows, the sign-in screen, or Remote Desktop and games (not tried).
- A signed installer or standalone `.exe`, and automatic updates.
- Advertising Windows support on PyPI or releasing a version for it, until the owner's try passes.
- macOS, and the new window on Linux.

## Open Questions

1. **Do you have a Windows machine, which version, and how should a build reach it?** Agents do not commit or push without your say. Assumed: you can try builds, and you copy the checkout over or ask for a push. Without a try, nothing marked [Windows] is verified.
2. **Do you need Cleanup (and `prompt`, `fix`) on Windows in this sprint, and which model do you use?** Assumed no: dictation first.
3. **You said the look "needs work": what did you mean?** Assumed: Smith's findings (STORY-SAYSO-24).
