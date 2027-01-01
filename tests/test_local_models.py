"""Hardened local model downloader tests using fake transports and temp dirs only."""

# ruff: noqa: S101
import gzip
import hashlib
import http.client
import io
import logging
import os
import threading
import urllib.error
import urllib.request
from pathlib import Path

import pytest

from sayso import local_models


def _make_asset(
    name: str, filename: str, raw: bytes
) -> tuple[local_models.ModelAsset, bytes]:
    compressed = gzip.compress(raw, mtime=0)
    asset = local_models.ModelAsset(
        name=name,
        filename=filename,
        compressed_size=len(compressed),
        compressed_sha256=hashlib.sha256(compressed).hexdigest(),
        raw_size=len(raw),
        raw_sha256=hashlib.sha256(raw).hexdigest(),
    )
    return asset, compressed


class _FakeResponse:
    def __init__(
        self,
        body: bytes,
        url: str,
        *,
        status: int = 200,
        headers: dict[str, str] | None = None,
        on_read=None,
        chunk_limit: int | None = None,
    ) -> None:
        self._buf = io.BytesIO(body)
        self._url = url
        self.status = status
        self.headers = (
            headers if headers is not None else {"Content-Length": str(len(body))}
        )
        self._on_read = on_read
        self._chunk_limit = chunk_limit
        self.closed = False

    def read(self, size: int = -1) -> bytes:
        if self._on_read is not None:
            self._on_read()
        if self._chunk_limit is not None and size > 0:
            size = min(size, self._chunk_limit)
        return self._buf.read(size)

    def geturl(self) -> str:
        return self._url

    def close(self) -> None:
        self.closed = True

    def __enter__(self):
        return self

    def __exit__(self, *_args) -> None:
        self.close()


class _FakeOpener:
    def __init__(self, handler) -> None:
        self._handler = handler
        self.calls: list[tuple[str, float]] = []

    def open(self, request, timeout: float = 15.0):
        url = request.full_url if hasattr(request, "full_url") else str(request)
        self.calls.append((url, timeout))
        return self._handler(url, timeout)


def _private_cache(tmp_path: Path) -> Path:
    cache = tmp_path / "tinyasr"
    cache.mkdir(mode=0o700)
    return cache


def _synthetic_assets(monkeypatch):
    a1, b1 = _make_asset("en-ru-uk", "en-ru-uk.tzf.gz", b"model-one-" * 2000)
    a2, b2 = _make_asset("silero_vad", "silero_vad.onnx.gz", b"vad-two-" * 500)
    monkeypatch.setattr(local_models, "ASSETS", (a1, a2))
    monkeypatch.setattr(
        local_models, "TOTAL_BYTES", a1.compressed_size + a2.compressed_size
    )
    return (a1, a2), {a1.url: b1, a2.url: b2}


def _wait_not_downloading(
    manager: local_models.LocalModelManager, timeout: float = 3.0
):
    deadline = threading.Event()
    for _ in range(int(timeout * 100)):
        snap = manager.snapshot()
        if snap.status != "downloading":
            return snap
        deadline.wait(0.01)
    raise AssertionError(f"Download did not finish; status={manager.snapshot()}")


def test_pinned_assets_match_phase0_and_exclude_tinylid():
    assert local_models.UPSTREAM_COMMIT == "c2e03f26442ab2e4b9e14c3919a85eede2f86d84"
    assert local_models.SOURCE_HOST == "raw.githubusercontent.com"
    names = [asset.filename for asset in local_models.ASSETS]
    assert names == ["en-ru-uk.tzf.gz", "silero_vad.onnx.gz"]
    assert all("tinylid" not in asset.filename for asset in local_models.ASSETS)
    assert all(
        asset.url.startswith("https://raw.githubusercontent.com/")
        for asset in local_models.ASSETS
    )
    en, vad = local_models.ASSETS
    assert (en.compressed_size, en.raw_size) == (33_400_935, 38_257_705)
    assert (
        en.compressed_sha256
        == "5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53"
    )
    assert (
        en.raw_sha256
        == "78ab8bfdf294829dcc804ec9403283bb9ce4e69483ea59812c49ea5934b7ee69"
    )
    assert (vad.compressed_size, vad.raw_size) == (1_936_861, 2_204_103)
    assert (
        vad.compressed_sha256
        == "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"
    )
    assert (
        vad.raw_sha256
        == "f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31"
    )
    assert local_models.TOTAL_BYTES == 35_337_796


def test_https_opener_excludes_unsafe_handlers():
    opener = local_models.build_https_opener()
    handler_types = tuple(type(handler) for handler in opener.handlers)
    assert urllib.request.HTTPSHandler in handler_types
    for forbidden in (
        urllib.request.FileHandler,
        urllib.request.FTPHandler,
        urllib.request.HTTPHandler,
        urllib.request.DataHandler,
    ):
        assert forbidden not in handler_types
    for bad_url in (
        "file:///etc/passwd",
        "ftp://example.invalid/a",
        "http://raw.githubusercontent.com/a",
    ):
        with pytest.raises(urllib.error.URLError, match="unknown url type"):
            opener.open(bad_url, timeout=1.0)


@pytest.mark.parametrize("code", [301, 302, 307, 308])
@pytest.mark.parametrize(
    "location",
    [
        "http://raw.githubusercontent.com/dkaraush/tinyasr/x",
        "https://evil.example/model.gz",
        "https://raw.githubusercontent.com/dkaraush/tinyasr/other",
    ],
)
def test_redirect_handler_refuses_all_3xx(code, location):
    opener = local_models.build_https_opener()
    redirect_handlers = [
        h for h in opener.handlers if isinstance(h, urllib.request.HTTPRedirectHandler)
    ]
    assert len(redirect_handlers) == 1
    req = urllib.request.Request(  # noqa: S310 - static pinned URL
        local_models.ASSETS[0].url
    )
    with pytest.raises(urllib.error.HTTPError) as caught:
        redirect_handlers[0].redirect_request(
            req, io.BytesIO(b""), code, "Redirect", {}, location
        )
    assert caught.value.code == code


def test_init_and_snapshot_never_download_or_hash(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    opener = _FakeOpener(lambda url, _t: _FakeResponse(payloads[url], url))
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.snapshot().status == "uncached"
    assert opener.calls == []

    # Same-size corrupt content still looks "ready" on cheap init/snapshot
    # (no 34 MiB hash on startup), but validate_file catches it on load.
    for asset in assets:
        (cache / asset.filename).write_bytes(b"x" * asset.compressed_size)
    manager2 = local_models.LocalModelManager(cache, opener=opener)
    assert manager2.snapshot().status == "ready"
    assert opener.calls == []
    with pytest.raises(ValueError, match=r"integrity|damaged"):
        local_models.validate_file(
            cache / assets[0].filename, assets[0], verify_hash=True
        )


def test_explicit_download_verifies_writes_private_atomic_and_reports_progress(
    tmp_path, monkeypatch
):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    seen_temp_modes: list[int] = []

    def handle(url: str, timeout: float):
        assert timeout == 15.0

        def inspect_temp():
            for entry in cache.iterdir():
                if entry.name.startswith(".sayso-dl-"):
                    seen_temp_modes.append(entry.lstat().st_mode & 0o777)

        return _FakeResponse(payloads[url], url, on_read=inspect_temp, chunk_limit=16)

    opener = _FakeOpener(handle)
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "ready"
    assert snap.downloaded_bytes == local_models.TOTAL_BYTES
    assert snap.total_bytes == local_models.TOTAL_BYTES
    assert snap.error is None
    assert [url for url, _ in opener.calls] == [a.url for a in assets]
    assert not any(p.name.startswith(".sayso-dl-") for p in cache.iterdir())
    if os.name == "posix":
        assert seen_temp_modes
        assert all(mode == 0o600 for mode in seen_temp_modes)
    for asset in assets:
        fp = local_models.validate_file(cache / asset.filename, asset, verify_hash=True)
        assert len(fp) == 4


def test_download_rejects_http_error_and_logs_status_only(
    tmp_path, monkeypatch, caplog
):
    assets, _ = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    failed: list[str] = []

    def handle(url: str, _timeout: float):
        raise urllib.error.HTTPError(
            url, 404, "secret-token-reason", {}, io.BytesIO(b"")
        )

    opener = _FakeOpener(handle)
    manager = local_models.LocalModelManager(
        cache, opener=opener, on_fail=lambda: failed.append("fail")
    )
    with caplog.at_level(logging.WARNING, logger="sayso.local_models"):
        assert manager.start_download() is True
        snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.DOWNLOAD_FAILED
    assert failed == ["fail"]
    assert "404" in caplog.text
    assert "secret-token-reason" not in caplog.text
    assert assets[0].url not in caplog.text
    assert str(cache) not in caplog.text


def test_download_rejects_oversized_or_mismatched_content_length(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    read_called = False

    def mark_read():
        nonlocal read_called
        read_called = True

    opener = _FakeOpener(
        lambda url, _t: _FakeResponse(
            payloads[url],
            url,
            headers={"Content-Length": str(assets[0].compressed_size + 10)},
            on_read=mark_read,
        )
    )
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.INTEGRITY_FAILED
    assert not read_called
    assert not list(cache.iterdir())


def test_download_rejects_oversized_body_without_content_length(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    tampered = payloads[assets[0].url] + b"extra"
    opener = _FakeOpener(lambda url, _t: _FakeResponse(tampered, url, headers={}))
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.INTEGRITY_FAILED
    assert not list(cache.iterdir())


def test_download_enforces_wall_clock_deadline(tmp_path, monkeypatch):
    _assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    now = [0.0]

    def clock() -> float:
        return now[0]

    def slow_read():
        now[0] += 10.0

    opener = _FakeOpener(
        lambda url, _t: _FakeResponse(
            payloads[url], url, on_read=slow_read, chunk_limit=16
        )
    )
    manager = local_models.LocalModelManager(
        cache, opener=opener, clock=clock, file_deadline=25.0
    )
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.DOWNLOAD_FAILED
    assert not list(cache.iterdir())


def test_download_rejects_unexpected_final_url(tmp_path, monkeypatch):
    _assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    opener = _FakeOpener(
        lambda url, _t: _FakeResponse(payloads[url], "https://evil.example/file.gz")
    )
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.DOWNLOAD_FAILED
    assert not list(cache.iterdir())


def test_download_rejects_sha_mismatch_gzip_bomb_and_trailing_bytes(
    tmp_path, monkeypatch
):
    cache = _private_cache(tmp_path)

    # 1) Trailing bytes after valid gzip stream (matching compressed size/sha if forged)
    raw = b"hello" * 100
    good_gz = gzip.compress(raw, mtime=0)
    with_trailing = good_gz + b"trail"
    a_trail = local_models.ModelAsset(
        name="en-ru-uk",
        filename="en-ru-uk.tzf.gz",
        compressed_size=len(with_trailing),
        compressed_sha256=hashlib.sha256(with_trailing).hexdigest(),
        raw_size=len(raw),
        raw_sha256=hashlib.sha256(raw).hexdigest(),
    )
    monkeypatch.setattr(local_models, "ASSETS", (a_trail,))
    monkeypatch.setattr(local_models, "TOTAL_BYTES", a_trail.compressed_size)
    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(with_trailing, url))
    )
    manager.start_download()
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.INTEGRITY_FAILED
    assert not list(cache.iterdir())

    # 2) Gzip bomb exceeding raw_size cap (compressed SHA matches to prove gunzip cap).
    bomb_raw = b"A" * 500_000
    bomb_gz = gzip.compress(bomb_raw, mtime=0)
    a_bomb = local_models.ModelAsset(
        name="en-ru-uk",
        filename="en-ru-uk.tzf.gz",
        compressed_size=len(bomb_gz),
        compressed_sha256=hashlib.sha256(bomb_gz).hexdigest(),
        raw_size=1024,
        raw_sha256=hashlib.sha256(b"A" * 1024).hexdigest(),
    )
    monkeypatch.setattr(local_models, "ASSETS", (a_bomb,))
    monkeypatch.setattr(local_models, "TOTAL_BYTES", a_bomb.compressed_size)
    manager2 = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(bomb_gz, url))
    )
    manager2.start_download()
    snap2 = _wait_not_downloading(manager2)
    assert snap2.status == "error"
    assert snap2.error == local_models.INTEGRITY_FAILED
    assert not list(cache.iterdir())

    # 3) Truncated gzip
    trunc_gz = good_gz[:-4]
    a_trunc = local_models.ModelAsset(
        name="en-ru-uk",
        filename="en-ru-uk.tzf.gz",
        compressed_size=len(trunc_gz),
        compressed_sha256=hashlib.sha256(trunc_gz).hexdigest(),
        raw_size=len(raw),
        raw_sha256=hashlib.sha256(raw).hexdigest(),
    )
    monkeypatch.setattr(local_models, "ASSETS", (a_trunc,))
    monkeypatch.setattr(local_models, "TOTAL_BYTES", a_trunc.compressed_size)
    manager3 = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(trunc_gz, url))
    )
    manager3.start_download()
    snap3 = _wait_not_downloading(manager3)
    assert snap3.status == "error"
    assert snap3.error == local_models.INTEGRITY_FAILED
    assert not list(cache.iterdir())


def test_cancel_mid_download_cleans_temp_preserves_cache_and_joins_boundedly(
    tmp_path, monkeypatch
):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    for asset in assets:
        (cache / asset.filename).write_bytes(payloads[asset.url])
    started = threading.Event()
    release = threading.Event()

    def block():
        started.set()
        release.wait(1.0)

    opener = _FakeOpener(
        lambda url, _t: _FakeResponse(payloads[url], url, on_read=block, chunk_limit=8)
    )
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    assert started.wait(1.0)
    assert manager.start_download() is False  # concurrent download blocked
    manager.cancel()
    release.set()
    # Existing valid cache remains untouched and status stays "ready".
    assert manager.snapshot().status == "ready"
    for asset in assets:
        assert (cache / asset.filename).read_bytes() == payloads[asset.url]
    assert not any(p.name.startswith(".sayso-dl-") for p in cache.iterdir())


def test_cancel_and_immediate_retry_generation_isolation(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    first_entered = threading.Event()
    release_first = threading.Event()
    attempt = [0]

    def handle(url: str, _timeout: float):
        if url == assets[0].url:
            attempt[0] += 1
            if attempt[0] == 1:

                def block():
                    first_entered.set()
                    release_first.wait(1.0)

                return _FakeResponse(
                    b"bad" * 100,
                    url,
                    headers={"Content-Length": str(len(payloads[url]))},
                    on_read=block,
                )
        return _FakeResponse(payloads[url], url)

    opener = _FakeOpener(handle)
    manager = local_models.LocalModelManager(cache, opener=opener)
    assert manager.start_download() is True
    assert first_entered.wait(1.0)
    manager.cancel()
    assert manager.snapshot().status == "uncached"
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    release_first.set()
    assert snap.status == "ready"
    assert manager.snapshot().status == "ready"
    for asset in assets:
        assert (cache / asset.filename).read_bytes() == payloads[asset.url]


def test_failed_download_then_retry_succeeds(tmp_path, monkeypatch):
    _assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    fail_once = [True]

    def handle(url: str, _timeout: float):
        if fail_once[0]:
            fail_once[0] = False
            raise urllib.error.URLError("private-host-detail")
        return _FakeResponse(payloads[url], url)

    manager = local_models.LocalModelManager(cache, opener=_FakeOpener(handle))
    manager.start_download()
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.DOWNLOAD_FAILED
    assert "private-host-detail" not in (snap.error or "")

    assert manager.start_download() is True
    snap2 = _wait_not_downloading(manager)
    assert snap2.status == "ready"
    assert snap2.error is None


@pytest.mark.skipif(os.name == "nt", reason="POSIX symlinks and modes")
def test_symlinked_leftover_temp_file_is_not_unlinked(tmp_path, monkeypatch):
    _assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    victim = tmp_path / "victim"
    victim.write_text("keep")
    leftover = cache / ".sayso-dl-leftover"
    leftover.symlink_to(victim)

    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(payloads[url], url))
    )
    manager.start_download()
    snap = _wait_not_downloading(manager)
    assert snap.status == "ready"
    assert leftover.is_symlink()
    assert victim.read_text() == "keep"


def test_probe_cache_warning_is_deduplicated_and_resets(tmp_path, monkeypatch, caplog):
    cache = tmp_path / "tinyasr"
    manager = local_models.LocalModelManager(cache)
    errors = iter(
        [
            ValueError("bad"),
            ValueError("bad"),
            PermissionError("denied"),
            PermissionError("denied"),
            FileNotFoundError("missing"),
            ValueError("bad again"),
        ]
    )

    def resolve(*, create=False):
        del create
        raise next(errors)

    monkeypatch.setattr(manager, "_resolve_cache", resolve)
    with caplog.at_level("WARNING", logger="sayso.local_models"):
        for _ in range(6):
            assert manager.snapshot().status == "uncached"
    warnings = [r.getMessage() for r in caplog.records if "unusable" in r.getMessage()]
    assert warnings == [
        "Local model cache unusable: ValueError",
        "Local model cache unusable: PermissionError",
        "Local model cache unusable: ValueError",
    ]


def test_resolve_cache_failure_in_download_reports_cache_unusable(
    tmp_path, monkeypatch
):
    _assets, payloads = _synthetic_assets(monkeypatch)
    cache = tmp_path / "tinyasr"
    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(payloads[url], url))
    )

    def broken(*, create=False):
        del create
        raise ValueError("unsafe cache dir")

    monkeypatch.setattr(manager, "_resolve_cache", broken)
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.CACHE_UNUSABLE


@pytest.mark.skipif(os.name == "nt", reason="POSIX symlinks/hardlinks/modes")
def test_validate_file_rejects_symlink_hardlink_mode_and_wrong_owner(
    tmp_path, monkeypatch
):
    asset, gz = _make_asset("en-ru-uk", "en-ru-uk.tzf.gz", b"data" * 100)
    cache = _private_cache(tmp_path)
    real = cache / asset.filename
    real.write_bytes(gz)
    real.chmod(0o600)

    fp = local_models.validate_file(real, asset, verify_hash=True)
    assert len(fp) == 4

    link = cache / "link.gz"
    link.symlink_to(real)
    with pytest.raises(ValueError, match=r"(?i)damaged|unsafe"):
        local_models.validate_file(link, asset, verify_hash=True)

    hard = cache / "hard.gz"
    os.link(real, hard)
    with pytest.raises(ValueError, match=r"(?i)damaged|unsafe"):
        local_models.validate_file(real, asset, verify_hash=True)
    hard.unlink()

    real.chmod(0o664)
    with pytest.raises(ValueError, match=r"(?i)damaged|unsafe"):
        local_models.validate_file(real, asset, verify_hash=True)
    real.chmod(0o600)

    monkeypatch.setattr(os, "getuid", lambda: real.lstat().st_uid + 1)
    with pytest.raises(ValueError, match=r"(?i)damaged|unsafe"):
        local_models.validate_file(real, asset, verify_hash=True)


def test_external_deletion_and_mark_invalid(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    for asset in assets:
        (cache / asset.filename).write_bytes(payloads[asset.url])
    manager = local_models.LocalModelManager(cache)
    assert manager.snapshot().status == "ready"
    (cache / assets[0].filename).unlink()
    assert manager.snapshot().status == "uncached"
    manager.mark_invalid()
    snap = manager.snapshot()
    assert snap.status == "error"
    assert snap.error == local_models.MISSING_OR_DAMAGED


def test_download_rejects_compressed_sha256_mismatch(tmp_path, monkeypatch):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    good = payloads[assets[0].url]
    corrupted = bytes([good[0] ^ 0xFF]) + good[1:]
    assert len(corrupted) == len(good)
    failed: list[str] = []

    def handle(url: str, _timeout: float):
        body = corrupted if url == assets[0].url else payloads[url]
        return _FakeResponse(body, url, headers={"Content-Length": str(len(body))})

    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(handle), on_fail=lambda: failed.append("fail")
    )
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.INTEGRITY_FAILED
    assert failed == ["fail"]
    assert not list(cache.iterdir())


def test_download_rejects_raw_sha256_mismatch(tmp_path, monkeypatch):
    cache = _private_cache(tmp_path)
    raw = b"hello-world" * 20
    gz = gzip.compress(raw, mtime=0)
    asset = local_models.ModelAsset(
        name="en-ru-uk",
        filename="en-ru-uk.tzf.gz",
        compressed_size=len(gz),
        compressed_sha256=hashlib.sha256(gz).hexdigest(),
        raw_size=len(raw),
        raw_sha256="0" * 64,
    )
    monkeypatch.setattr(local_models, "ASSETS", (asset,))
    monkeypatch.setattr(local_models, "TOTAL_BYTES", asset.compressed_size)
    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(lambda url, _t: _FakeResponse(gz, url))
    )
    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.INTEGRITY_FAILED
    assert not list(cache.iterdir())


@pytest.mark.parametrize("code", [301, 302, 303, 307, 308])
@pytest.mark.parametrize(
    "location",
    [
        "http://raw.githubusercontent.com/dkaraush/tinyasr/x",
        "https://evil.example/model.gz",
    ],
)
def test_opener_error_path_refuses_redirects_and_downgrades(code, location):
    opener = local_models.build_https_opener()
    req = urllib.request.Request(  # noqa: S310 - static pinned URL
        local_models.ASSETS[0].url
    )
    with pytest.raises(urllib.error.HTTPError) as caught:
        opener.error(
            "https",
            req,
            io.BytesIO(b""),
            code,
            "Redirect",
            {"Location": location},
        )
    assert caught.value.code == code


def test_cancel_and_immediate_retry_with_real_worker_overlap(tmp_path, monkeypatch):
    monkeypatch.setattr(local_models, "CANCEL_JOIN_TIMEOUT", 0.05)
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    first_entered = threading.Event()
    release_first = threading.Event()
    attempt = [0]
    failed: list[str] = []

    def handle(url: str, _timeout: float):
        if url == assets[0].url:
            attempt[0] += 1
            if attempt[0] == 1:

                def block():
                    first_entered.set()
                    release_first.wait(5.0)

                return _FakeResponse(
                    payloads[url],
                    url,
                    on_read=block,
                    chunk_limit=16,
                )
        return _FakeResponse(payloads[url], url)

    manager = local_models.LocalModelManager(
        cache, opener=_FakeOpener(handle), on_fail=lambda: failed.append("fail")
    )
    assert manager.start_download() is True
    assert first_entered.wait(1.0)
    stale_worker = manager._worker
    assert stale_worker is not None

    manager.cancel()
    assert stale_worker.is_alive()  # truly overlapping when retry starts
    assert manager.snapshot().status == "uncached"

    assert manager.start_download() is True
    snap = _wait_not_downloading(manager)
    assert snap.status == "ready"
    assert stale_worker.is_alive()  # still alive after attempt 2 finished

    release_first.set()
    stale_worker.join(timeout=2.0)
    assert not stale_worker.is_alive()
    assert manager.snapshot().status == "ready"
    assert failed == []
    for asset in assets:
        assert (cache / asset.filename).read_bytes() == payloads[asset.url]
    assert not any(p.name.startswith(".sayso-dl-") for p in cache.iterdir())


def test_incomplete_read_sets_error_and_cleans_temp(tmp_path, monkeypatch, caplog):
    assets, payloads = _synthetic_assets(monkeypatch)
    cache = _private_cache(tmp_path)
    failed: list[str] = []

    class _IncompleteResponse(_FakeResponse):
        def read(self, _size: int = -1) -> bytes:
            raise http.client.IncompleteRead(b"secret-partial-bytes", 10)

    opener = _FakeOpener(
        lambda url, _t: _IncompleteResponse(
            payloads[url],
            url,
            headers={"Content-Length": str(assets[0].compressed_size)},
        )
    )
    manager = local_models.LocalModelManager(
        cache, opener=opener, on_fail=lambda: failed.append("fail")
    )
    with caplog.at_level(logging.WARNING, logger="sayso.local_models"):
        assert manager.start_download() is True
        snap = _wait_not_downloading(manager)
    assert snap.status == "error"
    assert snap.error == local_models.DOWNLOAD_FAILED
    assert failed == ["fail"]
    assert "IncompleteRead" in caplog.text
    assert "secret-partial-bytes" not in caplog.text
    assert not list(cache.iterdir())
