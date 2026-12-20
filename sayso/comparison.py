"""Show what other models would have cleaned up. Nothing here touches the field."""

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path

from sayso.cleanup import CleanupError
from sayso.comparison_history import Run
from sayso.model_race import LIMIT
from sayso.text_diff import SAME, Segments, changes
from sayso.voice_command import (
    CLEANUP,
    PROMPT,
    Mode,
    model_context,
    validate_mode,
)

logger = logging.getLogger("sayso.comparison")

STAR = "\N{BLACK STAR}"  # a text glyph supported by Qt's default font
WAITING = "Stop dictating to compare the models."


@dataclass(frozen=True)
class Result:
    name: str
    summary: str
    diff: Segments = ()
    on: bool = True  # the box's checkbox
    locked: bool = False  # the chosen cleanup model always runs
    picked: bool = False  # Jev chose this one
    score: float | None = None
    seconds: float | None = None
    response_state: str = "waiting"
    timing_basis: str = "provider duration"
    response_detail: str = ""


def _result(
    name: str,
    seconds: float | None,
    text: str,
    cleaned: str,
    error: str | None,
    mode: Mode = CLEANUP,
) -> Result:
    """Every answer is timed; cleanups are diffed, prompt answers stay plain."""
    if error:
        timing = "" if seconds is None else f"{seconds:.1f}s "  # none: no answer
        return Result(
            name,
            f"{timing}{error}",
            seconds=seconds,
            response_state="failed",
            response_detail=error,
        )
    if mode == PROMPT:
        return Result(
            name,
            f"{seconds:.1f}s",
            ((SAME, cleaned.strip()),),
            seconds=seconds,
            response_state="success",
        )
    diff = changes(text, cleaned)
    if diff:
        return Result(
            name, f"{seconds:.1f}s", diff, seconds=seconds, response_state="success"
        )
    return Result(
        name,
        f"{seconds:.1f}s No changes",
        ((SAME, text.strip()),),
        seconds=seconds,
        response_state="success",
        response_detail="No changes",
    )


def _group_result(candidate, text: str, mode: Mode = CLEANUP) -> Result:
    """The star and score lead the title, so a narrow box never cuts them off."""
    score = "" if candidate.score is None else f"Jev {candidate.score:.0%}"
    mark = " ".join(filter(None, (STAR if candidate.picked else "", score)))
    if candidate.pending:
        return Result(candidate.name, "Working…", timing_basis="race-start elapsed")
    result = _result(
        candidate.name,
        candidate.seconds,
        text,
        candidate.cleaned,
        candidate.error,
        mode,
    )
    summary = " · ".join(filter(None, (mark, candidate.note, result.summary)))
    return replace(
        result,
        summary=summary,
        picked=candidate.picked,
        score=candidate.score,
        timing_basis="race-start elapsed",
    )


def _cached_box(boxes: dict, candidate, text: str, mode: Mode = CLEANUP) -> Result:
    """Cache built boxes per candidate so view polls stay O(1)."""
    built = boxes.get(candidate.name)
    if built is None or built[0] != candidate:
        built = boxes[candidate.name] = (
            candidate,
            _group_result(candidate, text, mode),
        )
    return built[1]


def _unanswered(old: Result, error: str | None) -> Result:
    if old.summary != "Working…":
        return old
    return Result(
        old.name,
        error or "Not run.",
        response_state="failed" if error else "unavailable",
        response_detail=error or "Not run.",
    )


def _background(job: Callable[[], None]) -> None:
    threading.Thread(target=job, daemon=True).start()


class Comparison:
    """A saved, default-off switch; results are kept in memory only."""

    def __init__(
        self,
        cleaners,
        path: Path,
        submit: Callable = _background,
        primary: Callable[[], str] = lambda: "Gemini",
        groups=(),
        switches=None,
        history=None,
    ) -> None:
        # "Best" and "First": when chosen, they run the models and fill their boxes.
        self._groups = {group.name: group for group in groups}
        # The group whose answers the boxes show, with the boxes already built.
        self._live: tuple | None = None
        self._switches = switches
        self._primary = primary  # name of the model doing the real cleanup
        self._cleaners = cleaners
        self._path = path
        self._submit = submit
        self._lock = threading.Lock()
        self._generation = 0
        self._history = history
        self._run = None
        self._results: tuple[Result, ...] = ()
        try:
            self.enabled = path.read_text().strip() == "on"
        except (OSError, UnicodeError):
            self.enabled = False
        self._prepare()

    def _prepare(self) -> None:
        """Warm the others only while comparing is on."""
        if self.enabled:
            for cleaner in self._others():
                cleaner.prepare()

    def _is_on(self, name: str) -> bool:
        return self._switches is None or self._switches.is_on(name)

    def _group(self):
        return self._groups.get(self._primary())

    def _others(self) -> list:
        """The checked models that comparison itself has to call."""
        if self._group():
            return []  # the group calls them; never call a model twice
        primary = self._primary()
        return [c for c in self._cleaners if c.name != primary and self._is_on(c.name)]

    def _names(self) -> tuple[str, ...]:
        """One box per model, the chosen one first."""
        names = tuple(cleaner.name for cleaner in self._cleaners)
        if self._group():
            return names
        primary = self._primary()
        return (primary, *(name for name in names if name != primary))

    @property
    def waiting_results(self) -> tuple[Result, ...]:
        """Configuration identities only, with no retained passage measurements."""
        return (
            tuple(self._box(name, None) for name in self._names())
            if self.enabled
            else ()
        )

    @property
    def results(self) -> tuple[Result, ...]:
        """While comparing there is always a box for every model."""
        if not self.enabled:
            return ()
        self._fill_group_boxes()
        with self._lock:
            known = {result.name: result for result in self._results}
        return tuple(self._box(name, known.get(name)) for name in self._names())

    def _box(self, name: str, result: Result | None) -> Result:
        locked = not self._group() and name == self._primary()
        on = locked or self._is_on(name)
        if result is None:
            result = Result(name, "Waiting for dictation" if on else "Off")
        return replace(
            result,
            on=on,
            locked=locked,
            response_state=result.response_state if on else "off",
            timing_basis="race-start elapsed" if self._group() else "provider duration",
        )

    @property
    def error(self) -> str | None:
        """A problem reading or saving the checkboxes."""
        return self._switches.error if self._switches else None

    def set_model_on(self, name: str, on: bool) -> None:
        """The checkbox: applies from the next cleanup."""
        self._switches.set(name, on)
        if on:
            for cleaner in self._cleaners:
                if cleaner.name == name and self.enabled:
                    cleaner.prepare()

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        if not enabled:
            self.clear()
        self._prepare()
        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            self._path.write_text("on\n" if enabled else "off\n")
        except OSError:
            logger.warning("The comparison preference could not be saved.")

    def clear(self, outcome="cancelled") -> None:
        with self._lock:
            if self._run is not None:
                self._run.finish(outcome)
                self._run = None
            self._generation += 1
            self._results = ()
            self._live = None

    def start(
        self, text: str, context: str, *, mode: Mode = CLEANUP
    ) -> Callable | None:
        """Starts the others. Returns how the primary model reports, or None if off.

        The primary does the real cleanup, so it is not called a second time here.
        """
        validated = validate_mode(mode)
        self.clear("superseded")
        if not self.enabled:
            return None
        effective_context = model_context(validated, context)
        primary, others, group = self._primary(), self._others(), self._group()
        if group:
            names = tuple(c.name for c in self._cleaners if self._is_on(c.name))
        else:
            names = (primary, *(cleaner.name for cleaner in others))
        with self._lock:
            generation = self._generation
            run = self._run = (
                Run(names, primary, validated, self._history) if self._history else None
            )
            self._results = tuple(Result(name, "Working…") for name in names)
        for cleaner in others:
            self._submit(
                self._job(generation, cleaner, text, effective_context, validated, run)
            )

        def report(
            seconds: float, cleaned: str, error: str | None, completed=None
        ) -> None:
            if run is not None:
                if not group:
                    run.measure(
                        model=primary,
                        seconds=seconds,
                        completed=completed
                        if completed is not None
                        else time.monotonic(),
                        outcome="failed" if error else "success",
                    )
                    run.decision()
                elif error and not run.resolved:
                    run.decision()
            if group:
                with self._lock:
                    if generation == self._generation:
                        self._live = (generation, group, text, validated, error, {})
            else:
                result = _result(primary, seconds, text, cleaned, error, validated)
                self._store(generation, result)

        report.measure = run
        return report

    def sync(self) -> None:
        if self._run is not None and time.monotonic() - self._run.started >= LIMIT:
            self._run.finish("partial")

    def _store(self, generation: int, result: Result) -> None:
        with self._lock:
            if generation == self._generation:
                self._results = tuple(
                    result if old.name == result.name else old for old in self._results
                )

    def _fill_group_boxes(self) -> None:
        """Read the group's answers; later ones can still arrive after the first."""
        with self._lock:
            live = self._live
        if not live:
            return
        generation, group, text, mode, error, boxes = live
        answers = {
            c.name: _cached_box(boxes, c, text, mode)
            for c in group.candidates(text, mode)
        }
        with self._lock:
            if generation == self._generation:
                self._results = tuple(
                    answers.get(old.name) or _unanswered(old, error)
                    for old in self._results
                )

    def _job(
        self, generation, cleaner, text, context, mode: Mode = CLEANUP, run=None
    ) -> Callable[[], None]:
        def work() -> None:
            started = time.monotonic()
            cleaned, failure = "", None
            if not cleaner.available:
                if run is not None:
                    run.measure(
                        model=cleaner.name,
                        seconds=None,
                        completed=None,
                        outcome="unavailable",
                    )
                self._store(
                    generation,
                    Result(
                        cleaner.name, "Not available.", response_state="unavailable"
                    ),
                )
                return
            try:
                cleaned = cleaner.clean(text, context, mode=mode)
                completed = time.monotonic()
            except CleanupError as error:
                completed = time.monotonic()
                failure = str(error)
            except Exception:
                completed = time.monotonic()
                failure = "Failed."  # diagnostics may contain the text
            elapsed = completed - started
            if run is not None:
                run.measure(
                    model=cleaner.name,
                    seconds=elapsed,
                    completed=completed,
                    outcome="failed" if failure else "success",
                )
            result = _result(cleaner.name, elapsed, text, cleaned, failure, mode)
            self._store(generation, result)

        return work

    def cancel(self) -> None:
        self.clear()
        for cleaner in self._cleaners:
            cleaner.cancel()
