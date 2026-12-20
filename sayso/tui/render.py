"""Terminal text for a PresentationState. Pure: no Textual widgets, no core objects."""

from rich.text import Text

from sayso.audio_level import METER_LABELS, SEGMENTS
from sayso.controller import HOLD_LABEL
from sayso.text_diff import ADDED, REMOVED

TONES = {"good": "green", "low": "yellow", "quiet": "red", "off": "grey50"}
MAX_CHOICES = 9


def meter_text(lit: int, tone: str) -> Text:
    color = TONES.get(tone, "grey50")
    label = METER_LABELS.get(tone, "Mic level")
    text = Text("Level ")
    text.append("█" * lit, style=color)
    text.append("░" * (SEGMENTS - lit), style="grey30")
    text.append(f"  {label}", style=color)
    return text


def status_text(state) -> Text:
    mic = state.microphone
    on = mic.toggle_label == "Stop"  # on, connecting and offline all offer Stop
    text = Text()
    text.append("● " if on else "○ ", style="bold green" if on else "grey50")
    text.append(mic.title, style="bold")
    if mic.hint:
        text.append(f"\n{mic.hint}", style="grey70")
    if state.error:
        text.append(f"\n{state.error}", style="bold red")
    elif state.retained_notice:
        text.append(f"\n{state.retained_notice}", style="yellow")
    text.append(
        f"\nMicrophone: {state.microphone_name or 'none found'}", style="grey50"
    )
    return text


def _flag(label: str, on: bool) -> str:
    return f"{label}: {'on' if on else 'off'}"


def options_text(state) -> Text:
    cleanup = state.cleanup
    parts = [
        f"[h] {_flag(HOLD_LABEL, state.hold)}",
        f"[c] {_flag('Cleanup', cleanup.enabled)}",
        f"[m] Model: {cleanup.model or 'none'}",
        f"[p] {_flag('Compare', cleanup.comparison.enabled)}",
    ]
    return Text("   ".join(parts))


def diff_text(segments) -> Text:
    """Removed text struck through in red, added text bold green, the rest plain."""
    text = Text()
    for kind, part in segments:
        if kind == REMOVED:
            text.append(part, style="red strike")
        elif kind == ADDED:
            text.append(part, style="bold green")
        else:
            text.append(part)
    return text


def cleanup_text(state) -> Text:
    cleanup = state.cleanup
    text = Text()
    if cleanup.view.message:
        text.append(cleanup.view.message + "\n", style="yellow")
    if cleanup.diff:
        text.append_text(diff_text(cleanup.diff))
    elif cleanup.copy_text:
        text.append(cleanup.copy_text)
    return text


def comparison_text(results) -> Text:
    text = Text()
    for number, result in enumerate(results[:MAX_CHOICES], 1):
        mark = " ★" if result.picked else ""
        text.append(f"[{number}] {result.name}{mark}", style="bold")
        text.append(f"  {result.summary}\n", style="grey70")
        if result.diff:
            text.append_text(diff_text(result.diff))
            text.append("\n")
        text.append("\n")
    return text
