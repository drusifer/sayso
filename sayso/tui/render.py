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


def _model_progress(local_model) -> str:
    done = local_model.downloaded_bytes / 1_048_576
    total = local_model.total_bytes / 1_048_576
    return f"{done:.1f} / {total:.1f} MiB"


def _append_local_model_status(text: Text, state) -> None:
    model = state.local_model
    if model.engine != "local":
        return
    if model.status == "uncached":
        text.append(
            "\nLocal speech models (~34 MiB) are not downloaded yet. "
            "Press [d] to download, or open Settings.",
            style="cyan",
        )
    elif model.status == "downloading":
        text.append(
            f"\nDownloading English (Local TinyASR) models… "
            f"{_model_progress(model)} ([d] Cancel download)",
            style="cyan",
        )
    elif model.status == "error":
        message = (
            model.error
            or "Local speech models are missing or damaged. "
            "Press [d] to retry, or open Settings."
        )
        if message != state.error:
            text.append(f"\n{message}", style="bold red")
        text.append("\nPress [d] to retry download, or open Settings.", style="yellow")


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
    _append_local_model_status(text, state)
    text.append(
        f"\nMicrophone: {state.microphone_name or 'none found'}", style="grey50"
    )
    text.append(f"\nSpeech: {state.local_model.engine_label}", style="grey50")
    return text


def _flag(label: str, on: bool) -> str:
    return f"{label}: {'on' if on else 'off'}"


def output_text(state) -> Text:
    text = Text(state.transcript)
    if state.draft:
        text.append(state.draft, style="italic grey70")
    return text


def options_text(state) -> Text:
    cleanup = state.cleanup
    parts = [
        f"[h] {_flag(HOLD_LABEL, state.hold)}",
        f"[c] {_flag('Cleanup', cleanup.enabled)}",
        f"[m] Model: {cleanup.model or 'none'}",
        f"[p] {_flag('Compare', cleanup.comparison.enabled)}",
    ]
    model = state.local_model
    if model.engine == "local" and model.status != "ready":
        label = (
            "Cancel download" if model.status == "downloading" else "Download models"
        )
        parts.append(f"[d] {label}")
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
