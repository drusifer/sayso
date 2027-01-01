"""Textual view of AppPresentation. Rules, state and privacy live in the shared core."""

from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import VerticalScroll
from textual.widgets import Footer, Header, Static

from sayso.audio_level import meter_state
from sayso.controller import POLL_MS
from sayso.tui import render
from sayso.tui.clipboard import copy

METER_MS = 80


class SaySoTui(App):
    """One screen; every action forwards to the plain presentation."""

    TITLE = "SaySo"
    CSS = """
    #status, #meter, #options { padding: 0 1; }
    #options { color: $text-muted; margin-bottom: 1; }
    #output-box, #cleanup-box, #compare-box { border: round $primary; height: auto;
        max-height: 40%; padding: 0 1; margin-bottom: 1; }
    """
    BINDINGS = [  # noqa: RUF012
        Binding("space", "toggle_mic", "Mic"),
        Binding("h", "hold", "Hold"),
        Binding("c", "cleanup", "Cleanup"),
        Binding("m", "model", "Model"),
        Binding("p", "compare", "Compare"),
        Binding("d", "local_models", "Download models"),
        Binding("y", "copy_cleaned", "Copy cleaned"),
        Binding("o", "copy_output", "Copy output"),
        Binding("e", "copy_old", "Copy old", show=False),
        Binding("s", "copy_said", "Copy said", show=False),
        Binding("q", "quit_app", "Quit"),
        *(Binding(str(n), f"choose({n})", show=False) for n in range(1, 10)),
    ]

    def __init__(self, presentation) -> None:
        super().__init__()
        self.presentation = presentation
        self._shown = 0.0
        self._last = None

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(id="status")
        yield Static(id="meter")
        yield Static(id="options")
        with VerticalScroll():
            for name, title in (
                ("output", "Output"),
                ("cleanup", "Cleanup"),
                ("compare", "Compare (1-9 chooses)"),
            ):
                box = Static(id=f"{name}-box")
                box.border_title = title
                yield box
        yield Footer()

    def on_mount(self) -> None:
        self.set_interval(POLL_MS / 1000, self.poll)
        self.set_interval(METER_MS / 1000, self.update_meter)
        self.poll()

    @property
    def state(self):
        return self.presentation.state

    def poll(self) -> None:
        self.show(self.presentation.refresh())

    def show(self, state) -> None:
        if state == self._last:
            return
        self._last = state
        self.query_one("#status", Static).update(render.status_text(state))
        self.query_one("#options", Static).update(render.options_text(state))
        self._fill("output", render.output_text(state))
        self._fill("cleanup", render.cleanup_text(state))
        results = state.cleanup.comparison.results
        self._fill("compare", render.comparison_text(results))

    def _fill(self, name: str, text: Text) -> None:
        box = self.query_one(f"#{name}-box", Static)
        box.display = bool(text.plain)
        box.update(text)

    def update_meter(self) -> None:
        self._shown, lit, tone = meter_state(self.presentation.level, self._shown)
        for meter in self.query("#meter"):  # gone once the screen closes
            meter.update(render.meter_text(lit, tone))

    def _copy(self, intent) -> None:
        if intent is not None:
            copy(intent.text, self.copy_to_clipboard)
            self.notify("Copied", timeout=1.5)

    def action_toggle_mic(self) -> None:
        self.show(self.presentation.toggle_mic())

    def action_hold(self) -> None:
        self.show(self.presentation.set_hold(not self.state.hold))

    def action_cleanup(self) -> None:
        self.show(self.presentation.set_cleanup(not self.state.cleanup.enabled))

    def action_model(self) -> None:
        cleanup = self.state.cleanup
        if cleanup.models:
            names = list(cleanup.models)
            index = names.index(cleanup.model) if cleanup.model in names else -1
            self.show(self.presentation.set_model(names[(index + 1) % len(names)]))

    def check_action(  # noqa: V105 - Textual framework hook
        self, action: str, _parameters: tuple[object, ...]
    ) -> bool | None:
        if action == "local_models":
            model = self.state.local_model
            return model.engine == "local" and model.status != "ready"
        return True

    def action_local_models(self) -> None:
        model = self.state.local_model
        if model.engine != "local":
            return
        if model.status == "downloading":
            self.show(self.presentation.cancel_download())
        elif model.status in ("uncached", "error"):
            self.show(self.presentation.download_models())

    def action_compare(self) -> None:
        self.show(
            self.presentation.set_compare(not self.state.cleanup.comparison.enabled)
        )

    def action_copy_cleaned(self) -> None:
        state = self.state
        if state.cleanup.diff:
            self._copy(self.presentation.copy_result("", state.revision))
        else:
            self._copy(self.presentation.copy_recovery("cleaned", state.revision))
        self.poll()

    def action_copy_output(self) -> None:
        self._recover("output")

    def action_copy_old(self) -> None:
        self._recover("old")

    def action_copy_said(self) -> None:
        self._recover("said")

    def _recover(self, kind: str) -> None:
        self._copy(self.presentation.copy_recovery(kind, self.state.revision))
        self.poll()

    def action_choose(self, number: int) -> None:
        results = self.state.cleanup.comparison.results
        if 0 < number <= len(results):
            name = results[number - 1].name
            self._copy(self.presentation.choose_result(name, self.state.revision))
            self.poll()

    def action_quit_app(self) -> None:
        self.exit()
