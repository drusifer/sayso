"""Run the checked models on a passage and let Jev pick the cleanup."""

import logging
import math
import time
from dataclasses import replace

from sayso.cleanup import CleanupError
from sayso.model_race import LIMIT, Candidate, ModelGroup, Race, no_answer_error
from sayso.voice_command import CLEANUP, Mode, model_context, validate_mode

logger = logging.getLogger("sayso.best_cleanup")

NAME = "Best (Jev)"
PATIENCE = 15.0  # then judge what has arrived


class InvalidScoresError(CleanupError):
    """Jev returned a distribution that cannot be ranked."""


class BestCleaner(ModelGroup):
    """Without a judgment, nothing is chosen for Jev."""

    name = NAME

    def __init__(
        self,
        cleaners,
        judge,
        switches,
        patience: float = PATIENCE,
        limit: float = LIMIT,
    ) -> None:
        super().__init__(cleaners, switches, limit)
        self._judge = judge
        self.patience = patience
        self._latest: tuple[str, Mode, tuple[Candidate, ...]] | None = None

    @property
    def available(self) -> bool:
        return self._judge.available and super().available

    def prepare(self) -> None:
        self._judge.prepare()
        super().prepare()

    def candidates(self, text: str, mode: Mode = CLEANUP) -> tuple[Candidate, ...]:
        """The latest answers, only if they match this exact text and mode."""
        validated = validate_mode(mode)
        if self._latest is None:
            return ()
        latest_text, latest_mode, entries = self._latest
        return entries if (latest_text, latest_mode) == (text, validated) else ()

    def clean(
        self, text: str, context: str = "", *, mode: Mode = CLEANUP, measure=None
    ) -> str:
        validated = validate_mode(mode)
        self.verdict = ""
        self._latest = None
        effective_context = model_context(validated, context)
        entries = self._collect(self._race(text, effective_context, validated, measure))
        self._latest = (text, validated, entries)
        # Identical answers are one candidate, so they do not split the vote.
        answers = list(dict.fromkeys(e.cleaned for e in entries if not e.error))
        if not answers:
            raise no_answer_error(validated)
        if len(answers) == 1:
            result = self._unjudged(text, validated, entries, answers[0])
            if measure is not None:
                measure.decision(
                    selected=(entries[_producer(entries, answers[0])].name,),
                    reason="single_answer",
                    judge_status="single_distinct_answer",
                )
            return result
        return self._judged(
            text, effective_context, validated, entries, answers, measure
        )

    def _unjudged(self, text: str, mode: Mode, entries: tuple, answer: str) -> str:
        """Nothing to choose between: use it, and say Jev was not asked."""
        names = ", ".join(e.name for e in entries if not e.error)
        producer = _producer(entries, answer)
        self.verdict = f"Only one distinct answer ({names}); Jev was not asked."
        self._latest = (
            text,
            mode,
            tuple(
                e if e.error else replace(e, note="Jev not asked", picked=i == producer)
                for i, e in enumerate(entries)
            ),
        )
        return answer

    def _judged(
        self,
        text: str,
        context: str,
        mode: Mode,
        entries: tuple,
        answers: list,
        measure=None,
    ) -> str:
        started = time.monotonic()
        try:
            _index, probabilities = self._judge.pick(text, context, answers, mode=mode)
            index = _winner(answers, entries, probabilities)
        except CleanupError as error:
            if measure is not None:
                measure.decision(
                    judge_status="invalid_scores"
                    if isinstance(error, InvalidScoresError)
                    else "failed",
                    judge_seconds=time.monotonic() - started,
                )
            self._latest = (
                text,
                mode,
                tuple(e if e.error else replace(e, note="not scored") for e in entries),
            )
            raise
        added = time.monotonic() - started
        scores = dict(zip(answers, probabilities, strict=True))
        chosen = answers[index]
        producer = _producer(entries, chosen)
        entries = tuple(
            e if e.error else replace(e, score=scores[e.cleaned], picked=i == producer)
            for i, e in enumerate(entries)
        )
        self._latest = (text, mode, entries)
        if measure is not None:
            picked = entries[producer]
            tied = sum(e.score == picked.score for e in entries) > 1
            measure.decision(
                selected=(picked.name,),
                reason="completion_tie" if tied else "jev_score",
                scores={e.name: e.score for e in entries},
                judge_status="scored",
                judge_seconds=added,
            )
        winners = ", ".join(e.name for e in entries if e.picked)
        score = f"{probabilities[index]:.0%}"
        self.verdict = f"Jev picked {winners} ({score}), adding {added:.2f}s."
        logger.info(
            "Jev picked=%s probability=%.2f candidates=%d elapsed_ms=%d mode=%s",
            winners,
            probabilities[index],
            len(answers),
            added * 1000,
            mode,
        )
        return chosen

    def _collect(self, race: Race) -> tuple:
        """Wait for all; a slow model is left behind once another has answered."""
        answered = False
        while answer := race.next(
            race.started + (self.patience if answered else self.limit)
        ):
            answered = answered or not answer.error
        if race._measure is not None:
            for candidate in race.snapshot():
                if candidate.pending:
                    race._measure.measure(
                        model=candidate.name,
                        seconds=None,
                        completed=None,
                        outcome="timeout",
                        basis="race_start",
                    )
        return tuple(
            replace(c, pending=False, error="Too slow to be judged.")
            if c.pending
            else c
            for c in race.snapshot()
        )

    def cancel(self) -> None:
        """Clear cached answers and cancel the judge; cleaners are owned elsewhere."""
        self._latest = None
        self._judge.cancel()


def _producer(entries, answer):
    """One producer wins even when several models produced the same answer."""
    return min(
        (i for i, e in enumerate(entries) if not e.error and e.cleaned == answer),
        key=lambda i: (
            entries[i].seconds if entries[i].seconds is not None else float("inf"),
            i,
        ),
    )


def _winner(answers, entries, probabilities):
    """Rank raw score, completion time, then configured order for exact ties."""
    if (
        not isinstance(probabilities, (list, tuple))
        or len(probabilities) != len(answers)
        or any(
            type(score) not in (int, float)
            or not math.isfinite(score)
            or not 0 <= score <= 1
            for score in probabilities
        )
    ):
        raise InvalidScoresError("Jev returned invalid scores. Original text kept.")
    completed = {
        answer: min(
            e.seconds if e.seconds is not None else float("inf")
            for e in entries
            if not e.error and e.cleaned == answer
        )
        for answer in answers
    }
    return min(
        range(len(answers)),
        key=lambda index: (-probabilities[index], completed[answers[index]], index),
    )
