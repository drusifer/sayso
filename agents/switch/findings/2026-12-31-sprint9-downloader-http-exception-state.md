# SEC-025: Uncaught `http.client.HTTPException` in `local_models._run()` can strand `status="downloading"`

- **Severity:** Low — A truncated chunked HTTP response raising `http.client.HTTPException` (e.g., `IncompleteRead`) during `response.read()` escapes `except (OSError, ValueError)` in `_run()`, leaving `ModelSnapshot.status` stuck in `"downloading"` (no data corruption or leak; temp file is still unlinked in `finally`).
- **Status:** Fixed
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `sayso/local_models.py:426`, `sayso/local_models.py:293-301`, `sayso/local_models.py:130-137`
- **Class / reference:** CWE-755 (Improper Handling of Exceptional Conditions), CWE-400 (Availability / stuck state)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | ~~Broaden `_run()`'s catch at `sayso/local_models.py:426` to catch `http.client.HTTPException`~~ **Done in `S9-3.1` and verified in `S9-4.2`.** | Fixed |
| Trin | ~~Add a fake-response test raising `http.client.IncompleteRead` from `response.read()`~~ **Done (`tests/test_local_models.py::test_incomplete_read_sets_error_and_cleans_temp`, verified in `S9-4.1`).** | Fixed |
| Switch | ~~Verify fix in Phase 5a review~~ **Verified in `S9-4.2` (`agents/switch/reviews/sprint9.md`).** | Fixed |

## Evidence

- **Reproduce / detect:** `sayso/local_models.py:426` catches `except (OSError, ValueError) as error:`; `sayso/local_models.py:513` calls `response.read(...)` without catching `http.client.HTTPException`. `issubclass(http.client.IncompleteRead, OSError)` is `False`.
- **Observed:** On `IncompleteRead` or other `HTTPException` during streaming, `_stream_and_commit`'s `finally` still unlinks the temp file and closes the fd, but `_run()` exits the daemon thread without clearing `_worker`/`_cancel` or transitioning `_snapshot` to `"error"`. Separate informational notes: (a) `LocalModelManager(cache_path=...)` calls `private_directory()` directly (expects an already-resolved path; production passes `cache_path=None` → `cache_dir("tinyasr")`); (b) `build_https_opener()` omits `ProxyHandler` (fail-closed; users behind `HTTPS_PROXY` cannot download unless explicitly added later).
- **Confidence:** High — directly inspected in `sayso/local_models.py`.

## Impact and Reachability

Reachable only on an explicit model download when an HTTP response fails mid-body with an `http.client.HTTPException`. User would have to click **Cancel** (or restart) to recover; no partial file is committed and no secret/internal text leaks.

## Recommendation

- **Fix:** In `sayso/local_models.py:426`, catch `(OSError, ValueError, http.client.HTTPException)` (or `Exception` after `_CancelledError`/`_DownloadError`) and log `type(error).__name__` only before calling `self._fail(generation, DOWNLOAD_FAILED)`.
- **Verify:** Synthetic `IncompleteRead` test passes, leaving cache empty and `status == "error"`.
- **Alternatives rejected:** Changing `validate_file` or `cache_dir` symlink rules (already fail-closed).

## Risk Acceptance

Not accepted.
