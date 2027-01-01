"""Explicit, cancellable, SHA-256-verified downloader and cache for TinyASR models.

Outbound requests run only when ``start_download()`` is called explicitly by the user.
Only the two Phase-0-verified English + VAD assets from the pinned upstream commit are
allowlisted (never ``tinylid``). Verified ``.gz`` files are stored in a private cache
directory and passed directly as ``Path`` objects with ``offline=True`` at load time.
"""

import contextlib
import hashlib
import http.client
import logging
import os
import ssl
import stat
import tempfile
import threading
import time
import urllib.error
import urllib.request
import zlib
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from sayso.system.paths import cache_dir, check_private_file, private_directory

__all__ = [
    "ASSETS",
    "CACHE_UNUSABLE",
    "DOWNLOAD_FAILED",
    "INTEGRITY_FAILED",
    "MISSING_OR_DAMAGED",
    "SOURCE_HOST",
    "TOTAL_BYTES",
    "UNCACHED_NOTICE",
    "UPSTREAM_COMMIT",
    "LocalModelManager",
    "ModelAsset",
    "ModelSnapshot",
    "build_https_opener",
    "validate_file",
]

logger = logging.getLogger("sayso.local_models")

UPSTREAM_COMMIT = "c2e03f26442ab2e4b9e14c3919a85eede2f86d84"
SOURCE_HOST = "raw.githubusercontent.com"
BASE_URL = f"https://{SOURCE_HOST}/dkaraush/tinyasr/{UPSTREAM_COMMIT}/models/"

CHUNK_SIZE = 65_536
SOCKET_TIMEOUT = 15.0
FILE_DEADLINE = 300.0
CANCEL_JOIN_TIMEOUT = 2.0

UNCACHED_NOTICE = (
    "Local speech models (~34 MiB) are not downloaded yet. "
    "Download them to dictate offline in English."
)
MISSING_OR_DAMAGED = (
    "Local speech models are missing or damaged. "
    "Download them again to use Local TinyASR."
)
CACHE_UNUSABLE = (
    "Local model cache directory cannot be used. Check its permissions and retry."
)
DOWNLOAD_FAILED = "Model download failed. Check your connection and retry."
INTEGRITY_FAILED = (
    "Local model download failed integrity verification. Retry the download."
)


@dataclass(frozen=True)
class ModelAsset:
    name: str
    filename: str
    compressed_size: int
    compressed_sha256: str
    raw_size: int
    raw_sha256: str

    @property
    def url(self) -> str:
        return BASE_URL + self.filename


# Verified against tinyasr==0.3.0 models.json and
# dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84 in Sprint 9 Phase 0.
ASSETS: tuple[ModelAsset, ...] = (
    ModelAsset(
        name="en-ru-uk",
        filename="en-ru-uk.tzf.gz",
        compressed_size=33_400_935,
        compressed_sha256=(
            "5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53"
        ),
        raw_size=38_257_705,
        raw_sha256=("78ab8bfdf294829dcc804ec9403283bb9ce4e69483ea59812c49ea5934b7ee69"),
    ),
    ModelAsset(
        name="silero_vad",
        filename="silero_vad.onnx.gz",
        compressed_size=1_936_861,
        compressed_sha256=(
            "4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13"
        ),
        raw_size=2_204_103,
        raw_sha256=("f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31"),
    ),
)
TOTAL_BYTES = sum(asset.compressed_size for asset in ASSETS)


@dataclass(frozen=True)
class ModelSnapshot:
    status: str  # "uncached" | "downloading" | "ready" | "error"
    downloaded_bytes: int = 0
    total_bytes: int = 0
    error: str | None = None


class _CancelledError(Exception):
    """Internal signal when the active download generation is cancelled."""


class _DownloadError(Exception):
    """Internal error carrying a safe, static user-facing message."""

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class _StrictRedirectHandler(urllib.request.HTTPRedirectHandler):
    """Refuse all 3xx redirects; raw.githubusercontent.com serves 200 directly."""

    def redirect_request(  # noqa: V105 - urllib.request.HTTPRedirectHandler hook
        self, req, fp, code, msg, headers, _newurl
    ):
        raise urllib.error.HTTPError(
            req.full_url, code, "Redirects are not permitted.", headers, fp
        )


def build_https_opener() -> urllib.request.OpenerDirector:
    """Create an HTTPS-only opener with default TLS verification and no redirects."""
    opener = urllib.request.OpenerDirector()
    opener.add_handler(
        urllib.request.HTTPSHandler(context=ssl.create_default_context())
    )
    opener.add_handler(urllib.request.UnknownHandler())
    opener.add_handler(urllib.request.HTTPDefaultErrorHandler())
    opener.add_handler(urllib.request.HTTPErrorProcessor())
    opener.add_handler(_StrictRedirectHandler())
    return opener


def _verify_asset_url(url: str) -> None:
    parts = urlsplit(url)
    if (
        parts.scheme != "https"
        or parts.hostname != SOURCE_HOST
        or parts.port not in (None, 443)
        or parts.username is not None
        or parts.password is not None
    ):
        raise _DownloadError(DOWNLOAD_FAILED)


def _check_file_stat(info: os.stat_result, expected_size: int) -> None:
    check_private_file(info, "cached model")
    if info.st_size != expected_size:
        raise ValueError("Cached model file is damaged.")


def validate_file(
    path: Path, asset: ModelAsset, *, verify_hash: bool = True
) -> tuple[int, int, int, int]:
    """Validate cache file metadata (and optional SHA-256) without following symlinks.

    Returns ``(st_dev, st_ino, st_size, st_mtime_ns)`` for TOCTOU-safe reuse checks.
    """
    info = path.lstat()
    _check_file_stat(info, asset.compressed_size)
    if not verify_hash:
        return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    descriptor = os.open(path, flags)
    try:
        opened = os.fstat(descriptor)
        _check_file_stat(opened, asset.compressed_size)
        if not os.path.samestat(info, opened):
            raise ValueError("Cached model file changed during open.")
        digest = hashlib.sha256()
        total = 0
        while chunk := os.read(descriptor, CHUNK_SIZE):
            total += len(chunk)
            if total > asset.compressed_size:
                raise ValueError("Cached model file integrity check failed.")
            digest.update(chunk)
        if (
            total != asset.compressed_size
            or digest.hexdigest() != asset.compressed_sha256
        ):
            raise ValueError("Cached model file integrity check failed.")
        return (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns)
    finally:
        os.close(descriptor)


def _feed_gzip(
    decompressor, data: bytes, raw_hash, total_raw: int, max_raw: int
) -> int:
    pending = data
    while pending:
        if decompressor.eof:
            raise _DownloadError(INTEGRITY_FAILED)
        remaining = max_raw - total_raw
        out = decompressor.decompress(pending, min(CHUNK_SIZE, remaining + 1))
        if len(out) > remaining:
            raise _DownloadError(INTEGRITY_FAILED)
        raw_hash.update(out)
        total_raw += len(out)
        if decompressor.eof and decompressor.unused_data:
            raise _DownloadError(INTEGRITY_FAILED)
        pending = decompressor.unconsumed_tail
    return total_raw


def _verify_gzip_fd(
    descriptor: int,
    asset: ModelAsset,
    cancel: threading.Event,
    clock: Callable[[], float],
    deadline: float,
) -> None:
    """Verify gzip contents via bounded streaming gunzip; reject trailing bytes."""
    os.lseek(descriptor, 0, os.SEEK_SET)
    decompressor = zlib.decompressobj(16 + zlib.MAX_WBITS)
    raw_hash = hashlib.sha256()
    total_raw = 0
    while chunk := os.read(descriptor, CHUNK_SIZE):
        if cancel.is_set():
            raise _CancelledError
        if clock() >= deadline:
            raise _DownloadError(DOWNLOAD_FAILED)
        try:
            total_raw = _feed_gzip(
                decompressor, chunk, raw_hash, total_raw, asset.raw_size
            )
        except zlib.error as error:
            logger.warning("Model gzip verification failed: %s", type(error).__name__)
            raise _DownloadError(INTEGRITY_FAILED) from None
    remaining = asset.raw_size - total_raw
    tail = decompressor.flush()
    if len(tail) > remaining:
        raise _DownloadError(INTEGRITY_FAILED)
    raw_hash.update(tail)
    total_raw += len(tail)
    if (
        not decompressor.eof
        or decompressor.unused_data
        or total_raw != asset.raw_size
        or raw_hash.hexdigest() != asset.raw_sha256
    ):
        raise _DownloadError(INTEGRITY_FAILED)


def _check_content_length(headers, expected_size: int) -> None:
    raw_length = headers.get("Content-Length") if headers is not None else None
    if raw_length is None:
        return
    try:
        declared = int(raw_length)
    except (TypeError, ValueError):
        raise _DownloadError(INTEGRITY_FAILED) from None
    if declared != expected_size:
        raise _DownloadError(INTEGRITY_FAILED)


def _safe_unlink(path: str, opened_stat: os.stat_result | None) -> None:
    if opened_stat is None:
        return
    with contextlib.suppress(FileNotFoundError):
        current = os.lstat(path)
        if stat.S_ISREG(current.st_mode) and os.path.samestat(current, opened_stat):
            os.unlink(path)


class LocalModelManager:
    """Manages local cache inspection and explicit cancellable downloads."""

    def __init__(
        self,
        cache_path: Path | None = None,
        *,
        opener=None,
        clock: Callable[[], float] = time.monotonic,
        socket_timeout: float = SOCKET_TIMEOUT,
        file_deadline: float = FILE_DEADLINE,
        on_fail: Callable[[], None] | None = None,
    ) -> None:
        self._cache_path = cache_path
        self._opener = opener
        self._clock = clock
        self._socket_timeout = socket_timeout
        self._file_deadline = file_deadline
        self._on_fail = on_fail
        self._lock = threading.Lock()
        self._generation = 0
        self._cancel: threading.Event | None = None
        self._worker: threading.Thread | None = None
        self._cache_warning: str | None = None
        self._snapshot = self._probe_cache()

    def _resolve_cache(self, *, create: bool) -> Path:
        if self._cache_path is None:
            return cache_dir("tinyasr", create=create)
        if create and not os.path.lexists(self._cache_path):
            try:
                self._cache_path.mkdir(mode=0o700)
            except FileExistsError:
                pass
        if os.path.lexists(self._cache_path):
            private_directory(self._cache_path)
        return self._cache_path

    def _probe_cache(self) -> ModelSnapshot:
        """Inspect path existence and file metadata only (no hashing or network)."""
        try:
            cache = self._resolve_cache(create=False)
            for asset in ASSETS:
                validate_file(cache / asset.filename, asset, verify_hash=False)
        except FileNotFoundError:
            self._cache_warning = None
            return ModelSnapshot(status="uncached", total_bytes=TOTAL_BYTES)
        except (OSError, ValueError) as error:
            kind = type(error).__name__
            if kind != self._cache_warning:
                self._cache_warning = kind
                logger.warning("Local model cache unusable: %s", kind)
            return ModelSnapshot(status="uncached", total_bytes=TOTAL_BYTES)
        self._cache_warning = None
        return ModelSnapshot(
            status="ready",
            downloaded_bytes=TOTAL_BYTES,
            total_bytes=TOTAL_BYTES,
        )

    def cache_files(self) -> tuple[Path, ...]:
        """Return expected cache file paths without creating directories or hashing."""
        cache = self._resolve_cache(create=False)
        return tuple(cache / asset.filename for asset in ASSETS)

    def snapshot(self) -> ModelSnapshot:
        """Return current state; detects external cache removal without hashing."""
        with self._lock:
            if self._snapshot.status in ("downloading", "error"):
                return self._snapshot
            self._snapshot = self._probe_cache()
            return self._snapshot

    def mark_invalid(self, error: str = MISSING_OR_DAMAGED) -> None:
        """Transition to ``error`` after load-time verification rejects cached files."""
        with self._lock:
            if self._snapshot.status != "downloading":
                self._snapshot = ModelSnapshot(
                    status="error",
                    downloaded_bytes=0,
                    total_bytes=TOTAL_BYTES,
                    error=error,
                )

    def start_download(self) -> bool:
        """Explicitly start downloading the pinned assets; False if already running."""
        with self._lock:
            if self._snapshot.status == "downloading":
                return False
            self._generation += 1
            generation = self._generation
            cancel = threading.Event()
            self._cancel = cancel
            self._snapshot = ModelSnapshot(
                status="downloading",
                downloaded_bytes=0,
                total_bytes=TOTAL_BYTES,
            )
            worker = threading.Thread(
                target=self._run,
                args=(generation, cancel),
                daemon=True,
                name="sayso-model-dl",
            )
            self._worker = worker
            worker.start()
            return True

    def cancel(self) -> None:
        """Cancel any active download and join its worker within a bounded timeout."""
        with self._lock:
            worker = self._worker
            cancel = self._cancel
            if cancel is not None:
                cancel.set()
            self._generation += 1
            self._worker = None
            self._cancel = None
            if self._snapshot.status == "downloading":
                self._snapshot = self._probe_cache()
        if worker is not None and worker is not threading.current_thread():
            worker.join(timeout=CANCEL_JOIN_TIMEOUT)

    def _run(self, generation: int, cancel: threading.Event) -> None:
        try:
            cache = self._resolve_cache(create=True)
        except (OSError, ValueError) as error:
            logger.warning("Local model cache unusable: %s", type(error).__name__)
            self._fail(generation, CACHE_UNUSABLE)
            return
        try:
            opener = self._opener if self._opener is not None else build_https_opener()
            completed = 0
            for asset in ASSETS:
                self._download_asset(
                    opener, cache, asset, generation, cancel, completed
                )
                completed += asset.compressed_size
        except _CancelledError:
            return
        except _DownloadError as error:
            self._fail(generation, error.message)
            return
        except (OSError, ValueError, http.client.HTTPException) as error:
            logger.warning("Model download setup failed: %s", type(error).__name__)
            self._fail(generation, DOWNLOAD_FAILED)
            return
        with self._lock:
            if generation == self._generation and not cancel.is_set():
                self._worker = None
                self._cancel = None
                self._snapshot = ModelSnapshot(
                    status="ready",
                    downloaded_bytes=TOTAL_BYTES,
                    total_bytes=TOTAL_BYTES,
                )

    def _download_asset(
        self,
        opener,
        cache: Path,
        asset: ModelAsset,
        generation: int,
        cancel: threading.Event,
        completed_before: int,
    ) -> None:
        _verify_asset_url(asset.url)
        deadline = self._clock() + self._file_deadline
        request = urllib.request.Request(  # noqa: S310 - _verify_asset_url pins host
            asset.url, method="GET"
        )
        try:
            response = opener.open(request, timeout=self._socket_timeout)
        except urllib.error.HTTPError as error:
            logger.warning("Model download failed: HTTP %d", error.code)
            raise _DownloadError(DOWNLOAD_FAILED) from None
        except Exception as error:
            logger.warning("Model download failed: %s", type(error).__name__)
            raise _DownloadError(DOWNLOAD_FAILED) from None
        with response:
            status = getattr(response, "status", 200)
            if status != 200:
                logger.warning("Model download failed: HTTP %d", status)
                raise _DownloadError(DOWNLOAD_FAILED)
            if response.geturl() != asset.url:
                logger.warning("Model download rejected unexpected final URL.")
                raise _DownloadError(DOWNLOAD_FAILED)
            _check_content_length(
                getattr(response, "headers", None), asset.compressed_size
            )
            self._stream_and_commit(
                response,
                cache,
                asset,
                generation,
                cancel,
                completed_before,
                deadline,
            )

    def _stream_and_commit(
        self,
        response,
        cache: Path,
        asset: ModelAsset,
        generation: int,
        cancel: threading.Event,
        completed_before: int,
        deadline: float,
    ) -> None:
        descriptor, temp_path = tempfile.mkstemp(prefix=".sayso-dl-", dir=cache)
        opened_stat: os.stat_result | None = None
        committed = False
        try:
            opened_stat = os.fstat(descriptor)
            self._write_verified(
                response,
                descriptor,
                asset,
                generation,
                cancel,
                completed_before,
                deadline,
            )
            _verify_gzip_fd(descriptor, asset, cancel, self._clock, deadline)
            os.close(descriptor)
            descriptor = -1
            dest = cache / asset.filename
            if os.path.lexists(dest) and stat.S_ISDIR(dest.lstat().st_mode):
                raise _DownloadError(DOWNLOAD_FAILED)
            with self._lock:
                if generation != self._generation or cancel.is_set():
                    raise _CancelledError
                os.replace(temp_path, dest)
                committed = True
        finally:
            if descriptor >= 0:
                os.close(descriptor)
            if not committed:
                _safe_unlink(temp_path, opened_stat)

    def _write_verified(
        self,
        response,
        descriptor: int,
        asset: ModelAsset,
        generation: int,
        cancel: threading.Event,
        completed_before: int,
        deadline: float,
    ) -> None:
        digest = hashlib.sha256()
        received = 0
        while True:
            if cancel.is_set():
                raise _CancelledError
            if self._clock() >= deadline:
                raise _DownloadError(DOWNLOAD_FAILED)
            remaining = asset.compressed_size - received
            chunk = response.read(min(CHUNK_SIZE, remaining + 1))
            if not chunk:
                break
            if self._clock() >= deadline:
                raise _DownloadError(DOWNLOAD_FAILED)
            if received + len(chunk) > asset.compressed_size:
                raise _DownloadError(INTEGRITY_FAILED)
            view = memoryview(chunk)
            while view:
                written = os.write(descriptor, view)
                view = view[written:]
            digest.update(chunk)
            received += len(chunk)
            self._update_progress(generation, completed_before + received)
        if (
            received != asset.compressed_size
            or digest.hexdigest() != asset.compressed_sha256
        ):
            raise _DownloadError(INTEGRITY_FAILED)

    def _update_progress(self, generation: int, downloaded: int) -> None:
        with self._lock:
            if (
                generation == self._generation
                and self._snapshot.status == "downloading"
            ):
                self._snapshot = ModelSnapshot(
                    status="downloading",
                    downloaded_bytes=downloaded,
                    total_bytes=TOTAL_BYTES,
                )

    def _fail(self, generation: int, message: str) -> None:
        notify = False
        with self._lock:
            if generation == self._generation:
                self._worker = None
                self._cancel = None
                self._snapshot = ModelSnapshot(
                    status="error",
                    downloaded_bytes=0,
                    total_bytes=TOTAL_BYTES,
                    error=message,
                )
                notify = self._on_fail is not None
        if notify and self._on_fail is not None:
            try:
                self._on_fail()
            except Exception as error:
                logger.debug(
                    "Download failure cue unavailable: %s", type(error).__name__
                )
