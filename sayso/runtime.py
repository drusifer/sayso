"""Shared application composition, imported after the shell has prepared its toolkit."""

from dataclasses import dataclass

from sayso import hotkey
from sayso.local_models import LocalModelManager
from sayso.speech_stream import SpeechBackend, SpeechChoice
from sayso.stt_stream import RemoteKyutaiBackend
from sayso.system.paths import config_dir
from sayso.tiny_asr_stream import LocalAsrEngine, LocalTinyAsrBackend


@dataclass
class Runtime:
    """Resources wired once; the Qt application owns their lifecycle."""

    dictation: object
    talk_mode: object
    cleanup: object
    sounds: object
    audio: object
    notifications: object
    shortcut_label: str = "Super+Z"
    local_models: object = None
    local_asr: object = None
    speech: object = None

    def close(self) -> None:
        from sayso.controller import release_resources

        release_resources(self.dictation, self.talk_mode)
        try:
            if self.speech is not None:
                self.speech.close()
            else:
                try:
                    if self.local_models is not None:
                        self.local_models.cancel()
                finally:
                    if self.local_asr is not None:
                        self.local_asr.close()
        finally:
            try:
                self.sounds.close()
            finally:
                try:
                    self.audio.close()
                finally:
                    self.notifications.close(final_warning=self.cleanup.quit_warning)


def stream_factory(  # noqa: V103 - compatibility API tested in test_runtime_local.py
    text_entry, sounds, audio, local_asr=None
):
    """A new speech stream per mic-on, selecting engine dynamically without fallback."""
    backends: list[SpeechBackend] = [
        RemoteKyutaiBackend(text_entry.commit_from_thread, sounds, audio)
    ]
    if local_asr is not None:
        backends.append(
            LocalTinyAsrBackend(
                None, local_asr, text_entry.commit_from_thread, sounds, audio
            )
        )
    return SpeechChoice(backends).open_stream


def create_runtime(host) -> Runtime:
    from sayso.best_cleanup import BestCleaner
    from sayso.cleanup import AgyCleaner
    from sayso.cleanup_mode import CleanupMode
    from sayso.codex_server import CodexCleaner
    from sayso.comparison import Comparison
    from sayso.dictation import Dictation
    from sayso.first_cleanup import FirstCleaner
    from sayso.jev_judge import JevJudge
    from sayso.model_choice import ModelChoice
    from sayso.model_switches import ModelSwitches
    from sayso.other_models import ClaudeCleaner
    from sayso.sound_cues import CLEANUP, FAILED
    from sayso.system.audio import AudioService
    from sayso.system.notify import Notifications
    from sayso.system.sounds import Sounds
    from sayso.tinker_cleanup import InklingCleaner

    hotkey.DEFAULT = host.KEY_NAME
    text_entry = host.create_text_entry()
    sounds = Sounds(paths=host.sound_paths())
    audio = AudioService()
    notifications = Notifications()
    models_manager = LocalModelManager(on_fail=lambda: sounds.play(FAILED))
    local_asr = LocalAsrEngine(models_manager)
    speech = SpeechChoice(
        (
            RemoteKyutaiBackend(text_entry.commit_from_thread, sounds, audio),
            LocalTinyAsrBackend(
                models_manager, local_asr, text_entry.commit_from_thread, sounds, audio
            ),
        ),
        filter_stream=host.filter_streams,
    )
    speech.log_startup()
    config = config_dir()
    inkling = InklingCleaner(str(config / "tinker.env"))
    models = (AgyCleaner(), ClaudeCleaner(), CodexCleaner(), inkling)
    switches = ModelSwitches(config / "models-off")
    judge = JevJudge(str(config / "typesafe.env"))
    best = BestCleaner(models, judge, switches)
    first = FirstCleaner(models, switches)
    choice = ModelChoice((*models, best, first), config / "cleanup-model")
    from sayso.comparison_history import History

    comparison = Comparison(
        models,
        config / "compare-mode",
        primary=lambda: choice.selected,
        groups=(best, first),
        switches=switches,
        history=History(),
    )
    cleanup = CleanupMode(
        choice,
        text_entry,
        config / "cleanup-mode",
        comparison=comparison,
        memory=text_entry.memory,  # `fix` reads what the input method records
        replacer=host.create_replacer(text_entry),
    )

    def report(reason):
        cleanup.error = reason
        notifications.notify(reason, "problem")

    text_entry.on_problem = report
    cleanup.on_applied = lambda: sounds.play(CLEANUP)
    cleanup.on_failed = lambda: sounds.play(FAILED)
    dictation = Dictation(speech.open_stream, text_entry, cleanup, speech=speech)
    dictation.on_failed = lambda: sounds.play(FAILED)
    talk_mode = host.create_talk_mode(dictation, text_entry)
    return Runtime(
        dictation,
        talk_mode,
        cleanup,
        sounds,
        audio,
        notifications,
        hotkey.load().label,
        local_models=models_manager,
        local_asr=local_asr,
        speech=speech,
    )
