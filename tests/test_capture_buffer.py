"""Raw capture backpressure/lifetime tests need no multimedia or GUI imports."""

# ruff: noqa: S101
import threading

from sayso.capture_buffer import CaptureBuffer


def test_audio_bursts_are_bounded_and_keep_recent_complete_samples():
    buffer = CaptureBuffer(capacity=8)
    buffer.feed(b"123456")
    buffer.feed(b"789012")
    assert buffer.read(8) == b"56789012"


def test_stop_discards_audio_and_unblocks_waiter():
    buffer = CaptureBuffer()
    result = []
    reader = threading.Thread(target=lambda: result.append(buffer.read(3840)))
    reader.start()
    buffer.close()
    reader.join(0.5)
    assert not reader.is_alive()
    assert result == [b""]
    buffer.feed(b"stale audio")
    assert buffer.read(3840) == b""


def test_missing_audio_times_out_and_cannot_replay_after_stall():
    buffer = CaptureBuffer(stall_seconds=0.01)
    assert buffer.read(3840) == b""
    buffer.feed(b"late")
    assert buffer.read(3840) == b""


def test_short_chunks_join_without_losing_partial_pcm_sample():
    buffer = CaptureBuffer()
    buffer.feed(b"abc")
    assert buffer.read(3840) == b"ab"
    buffer.feed(b"def")
    assert buffer.read(3840) == b"cdef"


def test_oversized_odd_burst_keeps_pcm_alignment_and_partial_sample():
    buffer = CaptureBuffer(capacity=8)
    buffer.feed(b"abcdefghijk")
    assert buffer.read(8) == b"efghij"
    buffer.feed(b"l")
    assert buffer.read(8) == b"kl"
