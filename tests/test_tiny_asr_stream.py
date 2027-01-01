"""LocalAsrEngine and TinyAsrStream tests using fake tinyasr and synthetic PCM only."""

# ruff: noqa: S101
import gzip
import hashlib
import logging
import os
import sys
import threading
import types
from dataclasses import dataclass
from pathlib import Path

import pytest

from sayso import local_models, tiny_asr_stream
from sayso.stt_stream import STATE_RECORDING, STATE_STOPPED, STATE_STOPPING


@dataclass(frozen=True)
class FakeWord:
    text: str
    start: float = 0.0
    end: float = 0.1
    join: bool = False


@dataclass(frozen=True)
class FakePartial:
    open: tuple[FakeWord, ...]
    tail: tuple[FakeWord, ...]


@dataclass(frozen=True)
class FakeCommit:
    words: tuple[FakeWord, ...]


class StreamLimitError(ValueError):
    """Matches tinyasr.StreamLimitError inheriting from ValueError."""


class FakeCapture:
    def __init__(self, chunks: list[bytes], *, block_after: bool = True) -> None:
        self._chunks = list(chunks)
        self._block_after = block_after
        self._closed = threading.Event()
        self.killed = False

    def read(self, _size: int) -> bytes:
        if self._chunks:
            return self._chunks.pop(0)
        if self._block_after:
            self._closed.wait(5.0)
        return b""

    def kill(self) -> None:
        self.killed = True
        self._closed.set()

    def wait(self) -> int:
        return 0


class FakeStream:
    def __init__(self, *, push_fn=None, finish_events=()) -> None:
        self._push_fn = push_fn
        self._finish_events = tuple(finish_events)
        self.pushed: list[bytes] = []
        self.finished = False
        self.closed = False

    def push(self, pcm: bytes):
        self.pushed.append(pcm)
        if self._push_fn is not None:
            return self._push_fn(len(self.pushed), pcm)
        return ()

    def finish(self):
        self.finished = True
        return self._finish_events

    def close(self) -> None:
        self.closed = True


class FakeModel:
    def __init__(self, stream_factory) -> None:
        self._stream_factory = stream_factory
        self.languages: list[str | None] = []

    def stream(self, *, language=None):
        self.languages.append(language)
        return self._stream_factory()


def _make_cached_assets(tmp_path: Path, monkeypatch):
    cache = tmp_path / "tinyasr"
    cache.mkdir(mode=0o700)
    assets = []
    for name, filename, raw in (
        ("en-ru-uk", "en-ru-uk.tzf.gz", b"model-raw-" * 40),
        ("silero_vad", "silero_vad.onnx.gz", b"vad-raw-" * 20),
    ):
        gz = gzip.compress(raw, mtime=0)
        asset = local_models.ModelAsset(
            name=name,
            filename=filename,
            compressed_size=len(gz),
            compressed_sha256=hashlib.sha256(gz).hexdigest(),
            raw_size=len(raw),
            raw_sha256=hashlib.sha256(raw).hexdigest(),
        )
        path = cache / filename
        path.write_bytes(gz)
        path.chmod(0o600)
        assets.append(asset)
    monkeypatch.setattr(local_models, "ASSETS", tuple(assets))
    monkeypatch.setattr(
        local_models, "TOTAL_BYTES", sum(a.compressed_size for a in assets)
    )
    manager = local_models.LocalModelManager(cache)
    return cache, tuple(assets), manager


def _wait_until(predicate, timeout: float = 3.0) -> bool:
    ev = threading.Event()
    for _ in range(int(timeout * 100)):
        if predicate():
            return True
        ev.wait(0.01)
    return False


def test_open_model_passes_explicit_paths_and_offline_true(tmp_path, monkeypatch):
    calls: list[tuple[tuple, dict]] = []
    sentinel = object()

    class _FakeTinyModel:
        def __init__(self, *args, **kwargs) -> None:
            calls.append((args, kwargs))

        def __new__(cls, *args, **kwargs):
            calls.append((args, kwargs))
            return sentinel

    fake_mod = types.ModuleType("tinyasr")
    fake_mod.Model = _FakeTinyModel
    monkeypatch.setitem(sys.modules, "tinyasr", fake_mod)
    asr = tmp_path / "en-ru-uk.tzf.gz"
    vad = tmp_path / "silero_vad.onnx.gz"
    result = tiny_asr_stream._open_model(asr, vad)
    assert result is sentinel
    assert calls == [((asr,), {"vad": vad, "offline": True})]


def test_engine_reuses_warm_model_and_invalidates_on_same_size_mtime_swap(
    tmp_path, monkeypatch
):
    cache, assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    loads: list[tuple[Path, Path]] = []

    def open_model(asr: Path, vad: Path):
        loads.append((asr, vad))
        return FakeModel(FakeStream)

    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=open_model)
    first = engine.ensure_loaded()
    second = engine.ensure_loaded()
    assert first is second
    assert len(loads) == 1

    # Replace file with a different inode having identical bytes, size, and mtime_ns.
    target = cache / assets[0].filename
    orig_stat = target.lstat()
    replacement = cache / "swap.tmp"
    replacement.write_bytes(target.read_bytes())
    replacement.chmod(0o600)
    os.utime(replacement, ns=(orig_stat.st_atime_ns, orig_stat.st_mtime_ns))
    os.replace(replacement, target)
    assert target.lstat().st_ino != orig_stat.st_ino
    assert target.lstat().st_size == orig_stat.st_size
    assert target.lstat().st_mtime_ns == orig_stat.st_mtime_ns

    third = engine.ensure_loaded()
    assert third is not first
    assert len(loads) == 2


def test_engine_rejects_tampered_or_symlinked_cache_and_marks_invalid(
    tmp_path, monkeypatch
):
    cache, assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    loads = 0

    def open_model(_asr: Path, _vad: Path):
        nonlocal loads
        loads += 1
        return FakeModel(FakeStream)

    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=open_model)
    # Same-size corruption must be caught by SHA-256 verification before Model().
    target = cache / assets[0].filename
    original = target.read_bytes()
    target.write_bytes(bytes([original[0] ^ 0xFF]) + original[1:])
    target.chmod(0o600)
    with pytest.raises(tiny_asr_stream.ModelInvalidError):
        engine.ensure_loaded()
    assert loads == 0
    assert manager.snapshot().status == "error"
    assert manager.snapshot().error == local_models.MISSING_OR_DAMAGED

    # Restore valid file, then replace with symlink — rejected without following.
    outside = tmp_path / "outside.gz"
    outside.write_bytes(original)
    outside.chmod(0o600)
    target.unlink()
    target.symlink_to(outside)
    with pytest.raises(tiny_asr_stream.ModelInvalidError):
        engine.ensure_loaded()
    assert loads == 0


def test_engine_close_does_not_block_on_slow_load(tmp_path, monkeypatch):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    entered = threading.Event()
    release = threading.Event()
    errors: list[Exception] = []

    def slow_open(_asr: Path, _vad: Path):
        entered.set()
        release.wait(5.0)
        return FakeModel(FakeStream)

    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=slow_open)
    loader = threading.Thread(
        target=lambda: _capture_error(engine.ensure_loaded, errors), daemon=True
    )
    loader.start()
    assert entered.wait(1.0)

    # close() must return immediately while slow_open is blocked.
    closed_done = threading.Event()
    closer = threading.Thread(
        target=lambda: (engine.close(), closed_done.set()), daemon=True
    )
    closer.start()
    assert closed_done.wait(0.5)

    release.set()
    loader.join(timeout=2.0)
    assert len(errors) == 1
    assert isinstance(errors[0], tiny_asr_stream.ModelLoadError)


def _capture_error(fn, out: list[Exception]) -> None:
    try:
        fn()
    except Exception as error:
        out.append(error)


def test_stream_emits_partial_before_commit_uses_en_and_flushes_on_stop(
    tmp_path, monkeypatch
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    order: list[tuple[str, str]] = []
    lifecycle: list[str] = []

    def push_fn(count: int, _pcm: bytes):
        if count == 1:
            return (
                FakePartial(
                    open=(FakeWord("hello"), FakeWord("world")),
                    tail=(FakeWord("?"),),
                ),
            )
        if count == 2:
            return (
                FakeCommit(
                    words=(
                        FakeWord("Hello"),
                        FakeWord("world"),
                        FakeWord(".", join=True),
                    )
                ),
            )
        return ()

    fake_stream = FakeStream(
        push_fn=push_fn,
        finish_events=(FakeCommit(words=(FakeWord("Bye."),)),),
    )
    fake_model = FakeModel(lambda: fake_stream)
    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=lambda *_: fake_model)
    loud_chunk = b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES
    capture = FakeCapture([loud_chunk, loud_chunk])

    stream = tiny_asr_stream.TinyAsrStream(
        engine,
        lambda text: order.append(("text", text)),
        on_partial=lambda text: order.append(("partial", text)),
        on_open=lambda: lifecycle.append("open"),
        on_close=lambda: lifecycle.append("closed"),
        on_fail=lambda: lifecycle.append("fail"),
        open_capture=lambda: capture,
    )
    assert stream.engine_kind == "local"
    assert stream.start() is True
    assert _wait_until(lambda: stream.connected and stream.level > 0)
    assert _wait_until(lambda: ("text", "Hello world. ") in order)
    assert fake_model.languages == ["en"]

    # On Commit, on_partial("") fires BEFORE on_text(...).
    commit_idx = order.index(("text", "Hello world. "))
    assert order[commit_idx - 1] == ("partial", "")
    assert order[0] == ("partial", "hello world ?")

    assert stream.stop() is True
    assert stream.state == STATE_STOPPING
    assert capture.killed is True
    assert _wait_until(lambda: stream.state == STATE_STOPPED)
    assert stream.words_confirmed is True
    assert stream.limit_reached is False
    assert stream.last_error is None
    assert lifecycle == ["open", "closed"]
    assert ("text", "Bye. ") in order
    assert order[-3:] == [("partial", ""), ("text", "Bye. "), ("partial", "")]


def test_stream_caps_and_strips_control_chars_from_partial_drafts(
    tmp_path, monkeypatch
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    partials: list[str] = []
    noisy = "ab\x00cd\x07ef\x1b[31m\x7f\tgh\nij" + ("z" * 5000)

    fake_stream = FakeStream(
        push_fn=lambda n, _p: (FakePartial((FakeWord(noisy),), ()),) if n == 1 else ()
    )
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(lambda: fake_stream)
    )
    capture = FakeCapture([b"\x00\x10" * tiny_asr_stream.FRAME_SAMPLES])
    stream = tiny_asr_stream.TinyAsrStream(
        engine,
        lambda _t: None,
        on_partial=partials.append,
        open_capture=lambda: capture,
    )
    assert stream.start() is True
    assert _wait_until(lambda: bool(partials))
    stream.stop()
    assert _wait_until(lambda: stream.state == STATE_STOPPED)
    draft = partials[0]
    assert len(draft) == tiny_asr_stream.MAX_DRAFT_CHARS
    assert "\x00" not in draft
    assert "\x07" not in draft
    assert "\x1b" not in draft
    assert "\x7f" not in draft
    assert "\t" in draft
    assert "\n" in draft


def test_release_while_loading_stays_silent_with_no_ready_or_words(
    tmp_path, monkeypatch
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    entered = threading.Event()
    release = threading.Event()
    events: list[str] = []
    typed: list[str] = []
    stream_created = False

    def make_model(_asr: Path, _vad: Path):
        entered.set()
        release.wait(5.0)

        def create_stream():
            nonlocal stream_created
            stream_created = True
            return FakeStream()

        return FakeModel(create_stream)

    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=make_model)
    capture = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES])
    stream = tiny_asr_stream.TinyAsrStream(
        engine,
        typed.append,
        on_open=lambda: events.append("open"),
        on_close=lambda: events.append("close"),
        on_fail=lambda: events.append("fail"),
        open_capture=lambda: capture,
    )
    assert stream.start() is True
    assert entered.wait(1.0)
    assert stream.state == STATE_RECORDING
    assert stream.connected is False
    assert stream.level == 0.0
    assert stream.stop() is True
    release.set()
    assert _wait_until(lambda: stream.state == STATE_STOPPED)
    assert stream_created is False
    assert events == []
    assert typed == []
    assert stream.last_error is None


def test_stream_limit_error_flushes_words_sets_flags_and_plays_fail_cue(
    tmp_path, monkeypatch
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    typed: list[str] = []
    partials: list[str] = []
    lifecycle: list[str] = []

    def push_fn(_n: int, _pcm: bytes):
        raise StreamLimitError("limit")

    fake_stream = FakeStream(
        push_fn=push_fn,
        finish_events=(FakeCommit(words=(FakeWord("last"), FakeWord("words."))),),
    )
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(lambda: fake_stream)
    )
    capture = FakeCapture([b"\x00\x20" * tiny_asr_stream.FRAME_SAMPLES])
    stream = tiny_asr_stream.TinyAsrStream(
        engine,
        typed.append,
        on_partial=partials.append,
        on_open=lambda: lifecycle.append("open"),
        on_close=lambda: lifecycle.append("close"),
        on_fail=lambda: lifecycle.append("fail"),
        open_capture=lambda: capture,
    )
    assert stream.start() is True
    assert _wait_until(lambda: stream.state == STATE_STOPPED)
    assert capture.killed is True
    assert stream.limit_reached is True
    assert stream.words_confirmed is True
    assert stream.last_error == tiny_asr_stream.LIMIT_REACHED
    assert "Any spoken words were kept" in stream.last_error
    assert typed == ["last words. "]
    assert partials[-1] == ""
    assert lifecycle == ["open", "fail"]


def test_model_load_failure_sanitizes_error_and_logs_type_only(
    tmp_path, monkeypatch, caplog
):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    failed: list[str] = []

    def broken_open(_asr: Path, _vad: Path):
        raise RuntimeError("secret-internal-path-and-draft")

    engine = tiny_asr_stream.LocalAsrEngine(manager, open_model=broken_open)
    capture = FakeCapture([])
    stream = tiny_asr_stream.TinyAsrStream(
        engine,
        lambda _t: None,
        on_fail=lambda: failed.append("fail"),
        open_capture=lambda: capture,
    )
    with caplog.at_level(logging.WARNING, logger="sayso.tiny_asr"):
        assert stream.start() is True
        assert _wait_until(lambda: stream.state == STATE_STOPPED)
    assert stream.last_error == tiny_asr_stream.LOAD_FAILED
    assert "secret-internal-path-and-draft" not in (stream.last_error or "")
    assert "secret-internal-path-and-draft" not in caplog.text
    assert "RuntimeError" in caplog.text
    assert failed == ["fail"]
    assert capture.killed is True


def test_capture_open_error_preserves_exact_16khz_message(tmp_path, monkeypatch):
    _cache, _assets, manager = _make_cached_assets(tmp_path, monkeypatch)
    engine = tiny_asr_stream.LocalAsrEngine(
        manager, open_model=lambda *_: FakeModel(FakeStream)
    )
    exact = "No microphone supporting 16 kHz mono PCM16 is available."

    def fail_open():
        raise OSError(exact)

    stream = tiny_asr_stream.TinyAsrStream(
        engine, lambda _t: None, open_capture=fail_open
    )
    assert stream.start() is False
    assert stream.last_error == exact
    assert stream.state == STATE_STOPPED
