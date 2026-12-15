"""Shared application composition, imported after the shell has prepared its toolkit."""

import logging
from dataclasses import dataclass

from sayso import server_config
from sayso.stt_stream import StreamingSTT, asr_url
from sayso.system.host import WINDOWS
from sayso.system.paths import config_dir

logger = logging.getLogger("sayso.runtime")


@dataclass
class Runtime:
    """Resources wired once; the Qt application owns their lifecycle."""

    dictation: object
    talk_mode: object
    cleanup: object
    sounds: object
    audio: object
    notifications: object

    def close(self) -> None:
        from sayso.controller import release_resources

        release_resources(self.dictation, self.talk_mode)
        try:
            self.sounds.close()
        finally:
            try:
                self.audio.close()
            finally:
                self.notifications.close(final_warning=self.cleanup.quit_warning)


def stream_factory(text_entry, sounds, audio):
    """A new speech stream per mic-on, on every platform."""
    from sayso.sound_cues import CLOSED, FAILED, READY

    def new_stream(on_text=None) -> StreamingSTT:
        server = server_config.load()
        return StreamingSTT(
            server.url,
            server.api_key,
            on_text or text_entry.commit_from_thread,
            on_open=lambda: sounds.play(READY),
            on_close=lambda: sounds.play(CLOSED),
            on_fail=lambda: sounds.play(FAILED),
            open_capture=audio.open_capture,
        )

    return new_stream


def create_runtime() -> Runtime:
    if WINDOWS:
        from sayso.win.runtime import create_runtime as create_windows_runtime

        return create_windows_runtime()
    from sayso.best_cleanup import BestCleaner
    from sayso.cleanup import AgyCleaner
    from sayso.cleanup_mode import CleanupMode
    from sayso.codex_server import CodexCleaner
    from sayso.comparison import Comparison
    from sayso.dictation import Dictation
    from sayso.first_cleanup import FirstCleaner
    from sayso.jev_judge import JevJudge
    from sayso.linux import desktop_setup, shortcut
    from sayso.linux.field_replace import FieldReplacer
    from sayso.linux.ibus_engine import IBusTextEntry, SaySoEngine
    from sayso.linux.portal_shortcut import PortalShortcut
    from sayso.model_choice import ModelChoice
    from sayso.model_switches import ModelSwitches
    from sayso.other_models import ClaudeCleaner
    from sayso.sound_cues import CLEANUP, FAILED
    from sayso.system.audio import AudioService
    from sayso.system.launch import installed_entry
    from sayso.system.notify import Notifications
    from sayso.system.sounds import Sounds
    from sayso.talk_mode import TalkMode
    from sayso.tinker_cleanup import InklingCleaner

    text_entry = IBusTextEntry()
    sounds = Sounds()
    audio = AudioService()
    notifications = Notifications()

    new_stream = stream_factory(text_entry, sounds, audio)
    server = server_config.load()
    if server.problem:
        logger.warning(server.problem)
    else:
        logger.info("Dictation server: %s", asr_url(server.url))
    config = config_dir()
    inkling = InklingCleaner(str(config / "tinker.env"))
    models = (AgyCleaner(), ClaudeCleaner(), CodexCleaner(), inkling)
    switches = ModelSwitches(config / "models-off")
    judge = JevJudge(str(config / "typesafe.env"))
    best = BestCleaner(models, judge, switches)
    first = FirstCleaner(models, switches)
    choice = ModelChoice((*models, best, first), config / "cleanup-model")
    comparison = Comparison(
        models,
        config / "compare-mode",
        primary=lambda: choice.selected,
        groups=(best, first),
        switches=switches,
    )
    cleanup = CleanupMode(
        choice,
        text_entry,
        config / "cleanup-mode",
        comparison=comparison,
        memory=text_entry.memory,  # `fix` reads what the input method records
        replacer=FieldReplacer(text_entry, text_entry.memory),
    )
    cleanup.on_applied = lambda: sounds.play(CLEANUP)
    cleanup.on_failed = lambda: sounds.play(FAILED)
    dictation = Dictation(
        new_stream,
        text_entry,
        cleanup,
        setup_problem=lambda: server_config.load().problem,
    )
    dictation.on_failed = lambda: sounds.play(FAILED)
    portal = PortalShortcut()
    SaySoEngine.on_shortcut_key_up = portal.key_up
    talk_mode = TalkMode(
        dictation,
        portal,
        shortcut.set_enabled,
        set_autostart=(desktop_setup.set_autostart if installed_entry() else None),
    )
    return Runtime(dictation, talk_mode, cleanup, sounds, audio, notifications)
