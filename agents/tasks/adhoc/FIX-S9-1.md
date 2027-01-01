- [x] **FIX-S9-1:** Fix live Linux cache failure (`~/.cache/sayso` created `0o755` by Qt for `qmlcache`/shader caches): accept non-group/world-writable `0o022` on `app_dir` while keeping `0o077` on `leaf_dir` (`tinyasr`) in `sayso/system/paths.py` (never `chmod`); deduplicate `_probe_cache()` warning log in `sayso/local_models.py`; emit static `CACHE_UNUSABLE` (registered in `sayso/notification_text.py` `_KNOWN`) instead of `DOWNLOAD_FAILED` when `_resolve_cache(create=True)` fails.
  (*Owner: Neo | Level: L1 | Trace: owner live Linux bug report; SEC-023 | Verification: `bobp make test-q ARGS="tests/test_paths.py tests/test_local_models.py tests/test_notifications.py tests/test_import_boundaries.py"`, `bobp make lint`, and read-only host probe `./venv/bin/python -c "from sayso.system.paths import cache_dir; print(repr(cache_dir('tinyasr', create=False)))"`.*)

```bobp-handoff
{"version": 2, "loop": "FIX-S9-1", "kind": "fix", "step": "1 - implementation",
 "output": "Surgical fix, regressions, lint PASS, and real-path read-only probe",
 "next": "Trin *qa verify FIX-S9-1"}
```

## Result
Neo fixed `paths.py` (`mode_mask=0o022` on `app_dir`, `0o077` on `leaf_dir`), `local_models.py` (warning dedup + `CACHE_UNUSABLE`), and `notification_text.py` (`_KNOWN`).
Trin PASS (`118 passed, 1 skipped`, host probe `755 ~/.cache/sayso` untouched / `tinyasr` uncreated), lint `10.00/10`, Switch CLEAR (gitleaks 420 commits / 0 leaks), Morpheus APPROVE (`LOOP_IMPL: S/S/S/S/S`).
