"""`py -m spikes.windows_trial.trial`: parked Windows typing/key probe.

Types a fixed line while a candidate key is held, or after it is tapped, and says
what it saw. No microphone, server, network or file, and no key but its own.
Standard library only, so it runs from a copied folder.
"""

import sys
import time
from collections.abc import Callable
from dataclasses import dataclass

from sayso.win import keys, native

POLL = 0.03  # how often the held keys are read
LATCH = 0.5  # a press released sooner than this is a tap
WORD_GAP = 0.3
SETTLE = 1.0  # after the key is up, before a modifier still down is called stuck

SAMPLE = (
    "Hello,",
    "World!",
    "Is",
    "it",
    "OK?",
    "Caf\N{LATIN SMALL LETTER E WITH ACUTE}",
    "na\N{LATIN SMALL LETTER I WITH DIAERESIS}ve",
    "fa\N{LATIN SMALL LETTER C WITH CEDILLA}ade;",
    "\N{LEFT DOUBLE QUOTATION MARK}curly\N{RIGHT DOUBLE QUOTATION MARK}",
    "it\N{RIGHT SINGLE QUOTATION MARK}s",
    "(50%):",
    "\N{EURO SIGN}5",
    "a@b.c",
    "\N{GRINNING FACE}",
    "done.",
)


@dataclass
class _Run:
    key: keys.Key
    started: float
    next_word: float
    typed: int = 0
    latched: bool = False
    elevated: bool = False
    refused: bool = False


class Trial:
    """One run per press. The sample is typed at most once in a run (H7)."""

    def __init__(self, windows, say: Callable[[str], None], clock) -> None:
        self._windows = windows
        self._say = say
        self._clock = clock
        self._runs = 0
        self._run: _Run | None = None
        self._ended: keys.Key | None = None  # once it is up, check the modifiers
        self._check_at = 0.0

    def press(self, key: keys.Key) -> None:
        run = self._run
        if run is not None:
            if run.latched:
                self._end("stopped by a second press")
            else:
                self._end("pressed again before its release was noticed")
            self._ended = key  # this is the key the owner is holding now
            return
        if self._ended:
            self._check_modifiers(key.held)
        self._runs += 1
        now = self._clock()
        # Nothing is typed before LATCH, so a tapped run types with the key up.
        self._run = _Run(key, started=now, next_word=now + LATCH)
        self._say(f"Run {self._runs}: {key.name} pressed")

    def tick(self) -> None:
        """Notice a release, then type the next word if one is due."""
        now = self._clock()
        if self._run:
            self._notice_release(now)
            self._type(now)
        elif self._ended and now >= self._check_at:
            if self._windows.is_down(self._ended.vk):
                self._check_at = now + SETTLE
            else:
                self._check_modifiers()

    def _notice_release(self, now: float) -> None:
        run = self._run
        if run.latched or all(self._windows.is_down(vk) for vk in run.key.held):
            return
        held = now - run.started
        self._say(f"  release noticed after {held:.2f} s")
        if held < LATCH:
            run.latched = True
            self._say("  a tap: typing until you press again")
        else:
            self._end("stopped at release")

    def _type(self, now: float) -> None:
        run = self._run
        if run is None or run.typed == len(SAMPLE) or now < run.next_word:
            return
        window = self._windows.foreground()
        run.elevated |= bool(window and window.elevated)
        if not self._windows.type_text(SAMPLE[run.typed] + " "):
            run.refused = True
        run.typed += 1
        run.next_word = now + WORD_GAP
        if run.typed == len(SAMPLE):
            then = "press the key again to end" if run.latched else "now let go"
            self._say(f"  sample finished: {then} this run")

    def _end(self, why: str) -> None:
        run, self._run = self._run, None
        self._say(f"  {why}; typed {run.typed} of {len(SAMPLE)} words")
        elevated = "yes" if run.elevated else "no"
        self._say(f"  administrator window in front: {elevated}")
        if run.refused:
            self._say("  Windows refused some keystrokes")
        self._ended = run.key
        self._check_at = self._clock() + SETTLE

    def _check_modifiers(self, held: tuple[int, ...] = ()) -> None:
        """Name the modifiers still down. `held` are down for a key just pressed."""
        self._ended = None
        down, unchecked = [], []
        for name, vks in keys.MODIFIERS.items():
            if set(vks) & set(held):
                unchecked.append(name)
            elif any(self._windows.is_down(vk) for vk in vks):
                down.append(name)
        line = f"  modifiers still down afterwards: {', '.join(down) or 'none'}"
        if unchecked:
            line += f" ({', '.join(unchecked)} not checked: held for this key)"
        self._say(line)


def _names(claimed: list[keys.Key]) -> str:
    names = [key.name for key in claimed]
    return " and ".join([", ".join(names[:-1]), names[-1]]) if names[1:] else names[0]


def _introduce(windows, say, claimed: list[keys.Key]) -> None:
    say("SaySo typing trial. It types a fixed line: no microphone, server or file.")
    say(
        f"While this runs, {_names(claimed)} do not work in any other app. "
        "Press Ctrl+C here, or close this window, to give them back."
    )
    if windows.self_elevated():
        say(
            "WARNING: this is running as administrator (or Windows would not say). "
            "Close it and start it from an ordinary terminal."
        )
    say("Click where you want the text, then either:")
    say("  hold a key: it types while you hold it, and stops when you let go;")
    say("  tap a key (under half a second): it types until you tap again.")
    say("The whole line should read:")
    say("  " + " ".join(SAMPLE))


def run(
    windows,
    say: Callable[[str], None] = print,
    clock: Callable[[], float] = time.monotonic,
    sleep: Callable[[float], None] = time.sleep,
) -> int:
    """Take the keys, watch them until Ctrl+C, and always give them back."""
    claimed: dict[int, keys.Key] = {}
    try:
        for ident, key in enumerate(keys.CANDIDATES, 1):
            error = windows.claim(ident, key)
            if error:
                say(
                    f"Could not take {key.name} (Windows error {error}): "
                    "another program probably has it."
                )
            else:
                claimed[ident] = key
        if not claimed:
            say("No key could be taken, so there is nothing to try.")
            return 1
        _introduce(windows, say, list(claimed.values()))
        trial = Trial(windows, say, clock)
        while True:
            ident = windows.pressed()
            if ident in claimed:
                trial.press(claimed[ident])
            trial.tick()
            sleep(POLL)
    except KeyboardInterrupt:
        say("Stopped. The keys are yours again.")
        return 0
    finally:
        for ident in claimed:
            windows.unclaim(ident)


def main() -> int:
    if sys.platform != "win32":
        print("This trial runs only on Windows.")
        return 2
    # A redirected console may not encode the sample; never crash over that.
    sys.stdout.reconfigure(errors="replace")
    return run(native.Native())


if __name__ == "__main__":
    sys.exit(main())
