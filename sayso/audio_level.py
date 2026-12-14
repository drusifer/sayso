"""How loud the microphone is, on a 0 to 1 scale. No GTK imports."""

import math

FLOOR_DB = -60.0  # empty meter
CEILING_DB = -6.0  # full meter

SEGMENTS, FALL, QUIET, GOOD = 20, 0.04, 0.28, 0.52
METER_LABELS = {"quiet": "Too quiet", "low": "A bit quiet", "good": "Good level"}
__all__ = ["FALL", "GOOD", "METER_LABELS", "QUIET", "SEGMENTS", "level"]


def meter_state(value: float | None, previous: float) -> tuple[float, int, str]:
    """The existing meter's peak fall, segment count and loudness category."""
    if value is None:
        return 0.0, 0, "off"
    shown = max(value, previous - FALL)
    rating = "good" if shown >= GOOD else "low" if shown >= QUIET else "quiet"
    return shown, max(1, round(shown * SEGMENTS)), rating


def level(samples: list[float]) -> float:
    """RMS loudness of floats in [-1, 1), placed on a decibel scale."""
    if not samples:
        return 0.0
    rms = math.sqrt(sum(value * value for value in samples) / len(samples))
    if rms <= 0:
        return 0.0
    decibels = 20 * math.log10(rms)
    return min(1.0, max(0.0, (decibels - FLOOR_DB) / (CEILING_DB - FLOOR_DB)))
