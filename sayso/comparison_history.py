"""Bounded local metadata writes; history retention is controlled by the owner."""

import json
import logging
import math
import threading
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from sayso.system.paths import append_private, log_file

logger = logging.getLogger("sayso.comparison_history")


class Run:
    """One generation's metadata; never holds text, results or provider errors."""

    def __init__(self, names, primary, mode, sink):
        if len(names) > 4 or any(not isinstance(n, str) or len(n) > 32 for n in names):
            raise ValueError("Comparison model inventory exceeds its bound.")
        self.started = time.monotonic()
        self._sink = sink
        self._lock = threading.RLock()
        self.closed = False
        self.resolved = False
        self.record = {
            "schema": 1,
            "started_at": datetime.now(UTC).isoformat(),
            "run_id": uuid.uuid4().hex,
            "mode": mode,
            "primary": primary,
            "selected_models": [],
            "selection_reason": "none",
            "outcome": "partial",
            "judge_status": "not_requested",
            "judge_ms": None,
            "elapsed_ms": 0,
            "candidates": [
                {
                    "model": name,
                    "outcome": "pending",
                    "elapsed_ms": None,
                    "timing_basis": "provider_start",
                    "completed_ms": None,
                    "completion_order": None,
                    "score": None,
                    "selected": False,
                }
                for name in names
            ],
        }
        self._emit("start")

    def _emit(self, event):
        try:
            self._sink(json.loads(json.dumps(dict(self.record, event=event))))
        except Exception:
            self._sink = lambda _record: None
            logger.warning("Comparison history logging failed.")

    def measure(self, *, model, seconds, completed, outcome, basis="provider_start"):
        with self._lock:
            if self.closed:
                return
            for candidate in self.record["candidates"]:
                if candidate["model"] == model and candidate["outcome"] == "pending":
                    candidate.update(
                        outcome=outcome,
                        elapsed_ms=_ms(seconds),
                        timing_basis=basis,
                        completed_ms=_ms(completed - self.started)
                        if completed is not None
                        else None,
                    )
            self._settle()

    def decision(
        self,
        *,
        selected=(),
        reason="none",
        scores=None,
        judge_status="not_requested",
        judge_seconds=None,
    ):
        with self._lock:
            if self.closed:
                return
            self.resolved = True
            self.record.update(
                selected_models=list(selected),
                selection_reason=reason,
                judge_status=judge_status,
                judge_ms=_ms(judge_seconds),
            )
            for candidate in self.record["candidates"]:
                candidate["selected"] = candidate["model"] in selected
                candidate["score"] = (scores or {}).get(candidate["model"])
            self._settle()

    def _settle(self):
        if self.resolved and all(
            c["outcome"] != "pending" for c in self.record["candidates"]
        ):
            successes = sum(
                c["outcome"] == "success" for c in self.record["candidates"]
            )
            outcome = (
                "completed"
                if successes == len(self.record["candidates"])
                else "partial"
            )
            failed = self.record["judge_status"] in (
                "failed",
                "invalid_scores",
                "unavailable",
            )
            self.finish(outcome if successes and not failed else "failed")

    def finish(self, outcome):
        with self._lock:
            if self.closed:
                return
            self.closed = True
            self.record["outcome"] = outcome
            if (
                outcome in ("cancelled", "superseded", "shutdown", "private")
                and not self.resolved
            ):
                self.record["judge_status"] = "cancelled"
            self.record["elapsed_ms"] = _ms(time.monotonic() - self.started)
            candidates = self.record["candidates"]
            completed = sorted(
                (i for i, c in enumerate(candidates) if c["completed_ms"] is not None),
                key=lambda i: (candidates[i]["completed_ms"], i),
            )
            for order, index in enumerate(completed, 1):
                candidates[index]["completion_order"] = order
            for candidate in candidates:
                if candidate["outcome"] == "pending":
                    candidate["outcome"] = (
                        "timeout" if outcome == "partial" else "cancelled"
                    )
            self._emit("finish")


def _ms(seconds):
    return (
        seconds * 1000
        if seconds is not None and math.isfinite(seconds) and seconds >= 0
        else None
    )


class History:
    """Serialize append operations and disable writes after one bounded warning."""

    def __init__(self, path: Path | None = None) -> None:
        self._path = path
        self._lock = threading.Lock()
        self._failed = False

    def __call__(self, record: dict) -> None:
        with self._lock:
            if self._failed:
                return
            try:
                _validate(record)
                data = (
                    json.dumps(record, allow_nan=False, separators=(",", ":")) + "\n"
                ).encode("utf-8")
                if len(data) > 8192:
                    raise ValueError("Comparison record exceeds its bound.")
                if self._path is None:
                    self._path = log_file("comparisons.jsonl")
                append_private(self._path, data)
            except (OSError, ValueError, TypeError):
                self._failed = True
                logger.warning("Comparison history logging failed; recording disabled.")


def _number(value, maximum=None):
    return value is None or (
        type(value) in (int, float)
        and math.isfinite(value)
        and value >= 0
        and (maximum is None or value <= maximum)
    )


def _validate(record):
    """Refuse unknown fields and arbitrary strings at the persistence boundary."""
    models = {"Gemini", "Claude", "Codex", "Inkling"}
    enums = {
        "event": {"start", "finish"},
        "mode": {"cleanup", "prompt"},
        "primary": models | {"Best (Jev)", "First"},
        "selection_reason": {
            "none",
            "first",
            "single_answer",
            "jev_score",
            "completion_tie",
        },
        "outcome": {
            "completed",
            "partial",
            "failed",
            "cancelled",
            "superseded",
            "shutdown",
            "private",
        },
        "judge_status": {
            "scored",
            "not_requested",
            "single_distinct_answer",
            "unavailable",
            "failed",
            "invalid_scores",
            "cancelled",
        },
    }
    fields = set(enums) | {
        "schema",
        "run_id",
        "started_at",
        "elapsed_ms",
        "judge_ms",
        "selected_models",
        "candidates",
    }
    if (
        set(record) != fields
        or type(record["schema"]) is not int
        or record["schema"] != 1
    ):
        raise ValueError("Invalid history schema.")
    for key, values in enums.items():
        if record[key] not in values:
            raise ValueError("Invalid history classification.")
    identifier = record["run_id"]
    if not isinstance(identifier, str) or uuid.UUID(hex=identifier).hex != identifier:
        raise ValueError("Invalid history identity.")
    stamp = record["started_at"]
    if not isinstance(stamp, str) or len(stamp) > 32 or not stamp.endswith("+00:00"):
        raise ValueError("Invalid history timestamp.")
    datetime.fromisoformat(stamp)
    if not all(_number(record[key]) for key in ("elapsed_ms", "judge_ms")):
        raise ValueError("Invalid history duration.")
    selected, candidates = record["selected_models"], record["candidates"]
    if (
        type(selected) is not list
        or len(selected) > 1
        or any(n not in models for n in selected)
    ):
        raise ValueError("Invalid history selection.")
    if type(candidates) is not list or len(candidates) > len(models):
        raise ValueError("Invalid history candidates.")
    names = []
    for candidate in candidates:
        if set(candidate) != {
            "model",
            "outcome",
            "elapsed_ms",
            "timing_basis",
            "completed_ms",
            "completion_order",
            "score",
            "selected",
        }:
            raise ValueError("Invalid candidate fields.")
        name = candidate["model"]
        if name not in models or name in names:
            raise ValueError("Invalid candidate model.")
        names.append(name)
        if candidate["outcome"] not in {
            "success",
            "failed",
            "unavailable",
            "timeout",
            "cancelled",
            "pending",
        } or candidate["timing_basis"] not in {"race_start", "provider_start"}:
            raise ValueError("Invalid candidate classification.")
        order = candidate["completion_order"]
        if order is not None and (
            type(order) is not int or not 1 <= order <= len(candidates)
        ):
            raise ValueError("Invalid completion order.")
        if not _number(candidate["score"], 1) or not all(
            _number(candidate[k]) for k in ("elapsed_ms", "completed_ms")
        ):
            raise ValueError("Invalid candidate measurement.")
        if type(candidate["selected"]) is not bool or candidate["selected"] != (
            name in selected
        ):
            raise ValueError("Invalid candidate selection.")
    if any(name not in names for name in selected):
        raise ValueError("Missing selected candidate.")
