# UAT Plan: Sprint 9 — Local TinyASR CPU Dictation (Phase 1 Slice)

- **Stories / criteria:** Phase 1 core seam & model downloader (`S9-1.1`, `S9-1.2`): `STORY-SAYSO-35` AC4 (audio seam only), `STORY-SAYSO-36` AC1–AC7 (cache/downloader seam only), `STORY-SAYSO-37` AC2/AC4/AC5/AC7 (config seam only), `SEC-021`, `SEC-023`
- **Environment and build:** Linux x86_64 (`main`, uncommitted Phase 0 + Phase 1 working tree over `v0.9.0`), Python `3.15.3` (`venv/bin/python`), `/home -> /var/home` ostree root; zero live network, microphone, clipboard, or provider calls. Windows `win_amd64`: **built, not verified on Windows**.
- **Date / tester:** 2026-12-31 / Trin (`*qa`)
- **Entry conditions:** `S9-0.1`/`S9-0.2` (Phase 0) and `S9-1.1`/`S9-1.2` (Phase 1) completed; `bobp` build slot owned by Trin (`build/build.out`).
- **Exit conditions:** All Phase 1 core-seam scenarios pass with zero regressions and clean lint; deferred UI/runtime/dictation criteria remain explicitly marked for Phases 3–5; hand off to Switch (`S9-2.2`).

## Scope & Honesty Note

Phase 1 implements **backend seam modules only** (`sayso/speech_engine.py`, `sayso/local_models.py`, `sayso/system/paths.py`, `sayso/system/audio.py`, `sayso/stt_stream.py`). Runtime wiring, `TinyAsrStream`, `Dictation` failure/cue handling, `notification_text._KNOWN` mappings, Settings/Main QML, and `sayso tui` belong to later Sprint 9 phases and are **not** claimed verified here.

## Scenarios

### UAT-S9-P1-01: Cross-host redirect refusal

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC4/AC5
- **Preconditions and data:** `build_https_opener()` with synthetic `urllib.request.Request` targeting pinned `ASSETS[0].url`; no network.
- **Steps:**
  1. Run `bobp make test-q ARGS="-k 'speech_engine or paths or audio or local_models'"`.
  2. Exercises `test_redirect_handler_refuses_all_3xx` (301/302/307/308 → `https://evil.example/model.gz` and `https://raw.githubusercontent.com/dkaraush/tinyasr/other`) and QA-added `test_opener_error_path_refuses_redirects_and_downgrades` (301/302/303/307/308 through `OpenerDirector.error()`).
- **Expected observable outcome:** Every 3xx redirect raises `urllib.error.HTTPError` with the original status code; no follow-up request occurs.
- **Actual outcome:** All parametrized cases passed inside the 108-pass run; zero outbound requests.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py::test_redirect_handler_refuses_all_3xx`, `::test_opener_error_path_refuses_redirects_and_downgrades`; `build/build.out` (exit 0).

### UAT-S9-P1-02: HTTPS→HTTP downgrade and non-HTTPS scheme refusal

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC4/AC5
- **Preconditions and data:** `build_https_opener()` inspected directly; fake redirect target `http://raw.githubusercontent.com/dkaraush/tinyasr/x` and direct `file:///etc/passwd`, `ftp://example.invalid/a`, `http://raw.githubusercontent.com/a`.
- **Steps:**
  1. Run `test_https_opener_excludes_unsafe_handlers`, `test_redirect_handler_refuses_all_3xx`, and `test_opener_error_path_refuses_redirects_and_downgrades` in the targeted pytest run.
- **Expected observable outcome:** `FileHandler`, `FTPHandler`, `HTTPHandler`, and `DataHandler` are absent; non-HTTPS URLs raise `URLError("unknown url type")`; 3xx redirects to `http://` raise `HTTPError`.
- **Actual outcome:** All scheme exclusions and downgrade refusals passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py`; `build/build.out` (108 passed, 1 skipped, 3.21s).

### UAT-S9-P1-03: Slow-drip wall-clock deadline, unexpected final URL, and sanitized HTTP errors

- **Linked criterion:** `SEC-021`, `SEC-023`; `STORY-SAYSO-36` AC5
- **Preconditions and data:** Temp private cache (`0o700`), synthetic `ASSETS`, fake clock advancing `+10.0s` per read against `file_deadline=25.0s`, fake response returning `https://evil.example/file.gz`, and fake `HTTPError(404, "secret-token-reason")`.
- **Steps:**
  1. Run `test_download_enforces_wall_clock_deadline`, `test_download_rejects_unexpected_final_url`, and `test_download_rejects_http_error_and_logs_status_only`.
- **Expected observable outcome:** Slow-drip aborts with `status="error"`, static `DOWNLOAD_FAILED`, and empty cache; unexpected final URL is rejected; HTTP 404 logs integer status only without reason string, URL, or cache path, and fires `on_fail`.
- **Actual outcome:** All three cases passed; temp dir remained empty on failure and logs contained only `404`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py`; `build/build.out` (exit 0).

### UAT-S9-P1-04: Oversized `Content-Length` and oversized body without `Content-Length`

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC4/AC5
- **Preconditions and data:** Temp private cache, fake responses with `Content-Length = compressed_size + 10` and with missing `Content-Length` + 5 extra bytes.
- **Steps:**
  1. Run `test_download_rejects_oversized_or_mismatched_content_length` and `test_download_rejects_oversized_body_without_content_length`.
- **Expected observable outcome:** Oversized `Content-Length` fails before `response.read()` is called; oversized body without `Content-Length` stops once exceeding `compressed_size`; both set `INTEGRITY_FAILED` and leave cache empty.
- **Actual outcome:** Both passed with empty cache and `read_called == False` on the `Content-Length` case.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py`; `build/build.out` (exit 0).

### UAT-S9-P1-05: Gzip bomb, trailing bytes, and truncated gzip rejection

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC4/AC5
- **Preconditions and data:** Temp private cache; synthetic assets whose `compressed_sha256` matches the crafted payloads so the bounded streaming gunzip checks execute directly: 500 KB compressed stream vs `raw_size=1024`, valid gzip + `b"trail"`, and gzip truncated by 4 bytes.
- **Steps:**
  1. Run `test_download_rejects_sha_mismatch_gzip_bomb_and_trailing_bytes`.
- **Expected observable outcome:** All three crafted payloads are rejected with `INTEGRITY_FAILED` before `os.replace`, leaving cache empty.
- **Actual outcome:** Passed; all three rejected cleanly with empty cache. Code inspection (`sayso/local_models.py:214-265`) also confirmed multi-member concatenated gzip streams are rejected via `decompressor.eof` and `decompressor.unused_data`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py::test_download_rejects_sha_mismatch_gzip_bomb_and_trailing_bytes`; `build/build.out` (exit 0).

### UAT-S9-P1-06: SHA-256 mismatch (compressed download, decompressed raw, and cached file)

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC4/AC7
- **Preconditions and data:** Temp private cache; QA-added tests sending (a) exact `compressed_size` bytes with valid `Content-Length` and one flipped byte, and (b) valid gzip matching `compressed_size`/`compressed_sha256`/`raw_size` with wrong `raw_sha256`; plus existing same-size corrupt cache file check via `validate_file(..., verify_hash=True)`.
- **Steps:**
  1. Run `test_download_rejects_compressed_sha256_mismatch`, `test_download_rejects_raw_sha256_mismatch`, and `test_init_and_snapshot_never_download_or_hash`.
- **Expected observable outcome:** Both download-path mismatches end in `status="error"` / `INTEGRITY_FAILED` with empty cache (and `on_fail` invoked for compressed mismatch); `validate_file(..., verify_hash=True)` rejects same-size corrupt cached files.
- **Actual outcome:** All three passed (QA-added tests closed the gap where Neo's test only mutated `compressed_sha256` to match tampered payloads).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py::test_download_rejects_compressed_sha256_mismatch`, `::test_download_rejects_raw_sha256_mismatch`, `::test_init_and_snapshot_never_download_or_hash`; `build/build.out` (exit 0).

### UAT-S9-P1-07: Cancel mid-download, immediate retry race, symlinked temp leftover, and retry after failure

- **Linked criterion:** `SEC-021`; `STORY-SAYSO-36` AC3/AC5
- **Preconditions and data:** Temp private cache, blocking fake responses, pre-populated valid cache (cancel-preserves-cache check), symlinked `.sayso-dl-leftover -> victim`, and QA-added overlap test with `CANCEL_JOIN_TIMEOUT = 0.05` where Thread 1 stays alive until after Thread 2 commits `ready`.
- **Steps:**
  1. Run `test_cancel_mid_download_cleans_temp_preserves_cache_and_joins_boundedly`, `test_cancel_and_immediate_retry_generation_isolation`, `test_cancel_and_immediate_retry_with_real_worker_overlap`, `test_failed_download_then_retry_succeeds`, and `test_symlinked_leftover_temp_file_is_not_unlinked`.
- **Expected observable outcome:** Concurrent `start_download()` returns `False`; cancel returns cleanly to `ready` (if previously cached) or `uncached` (if uncached) with no `.sayso-dl-*` leftovers; overlapping stale Thread 1 cannot overwrite Thread 2's committed files, revert `ready`, or fire `on_fail`; retry after `URLError` succeeds without leaking exception text; symlinked `.sayso-dl-leftover` and its target survive intact.
- **Actual outcome:** All five passed. Note: Neo's original `test_cancel_and_immediate_retry_generation_isolation` waited 1.0s inside a 2.0s `cancel()` join so Thread 1 exited before Thread 2 started; Trin's `test_cancel_and_immediate_retry_with_real_worker_overlap` verified true concurrency (`stale_worker.is_alive()` asserted before retry and after attempt 2 finished).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py`; `build/build.out` (exit 0).

### UAT-S9-P1-08: `cache_dir` traversal rejection and symlinked `/home -> /var/home` root

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-36` AC6
- **Preconditions and data:** Isolated `tmp_path` with `XDG_CACHE_HOME`; Linux symlink `home -> var/home`, symlinked leaf `other -> outside`, symlinked `XDG_CACHE_HOME` base, `0o755` `sayso`/`tinyasr` dirs, and monkeypatched `os.getuid`.
- **Steps:**
  1. Run `test_cache_dir_rejects_empty_and_traversal_names`, `test_cache_dir_is_private_and_lookup_does_not_create`, `test_cache_dir_allows_symlinked_home_prefix_without_weakening_leaves`, `test_cache_dir_rejects_symlink_base_and_bad_leaf_mode_without_chmod`, and `test_cache_dir_rejects_foreign_leaf_without_chmod`.
- **Expected observable outcome:** `""`, `"."`, `".."`, `"../other"`, `"sub/file"`, and `r"sub\file"` raise `ValueError("...basename...")`; `create=False` creates nothing; symlinked `home` prefix resolves to `var/home` with `0o700` `sayso` and `tinyasr` leaves; symlinked leaf, symlinked base, `0o755` dirs, and wrong UID are all rejected without calling `chmod`.
- **Actual outcome:** All five passed. Note for Switch/Morpheus: `LocalModelManager(cache_path=...)` calls `private_directory()` directly (rejecting unresolved symlinked parents if a caller passes one), whereas production passes `cache_path=None` (`cache_dir("tinyasr")`), which resolves `/home -> /var/home`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_paths.py`; `build/build.out` (exit 0).

### UAT-S9-P1-09: Corrupt, invalid, unreadable, and locked `speech-engine`

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-37` AC5/AC7 (config seam)
- **Preconditions and data:** Isolated `tmp_path` `speech-engine` with 8 corrupt byte payloads, directory at `speech-engine`, allowlist-rejected strings, and QA-added `PermissionError("secret-lock-detail")` via monkeypatched `builtins.open`.
- **Steps:**
  1. Run `test_corrupt_or_invalid_file_raises_value_error_without_echoing_value`, `test_unreadable_directory_raises_value_error_with_type_only`, `test_locked_permission_error_raises_value_error_without_leaking_path`, and `test_check_and_save_reject_values_outside_allowlist`.
- **Expected observable outcome:** All raise `ValueError` with no silent fallback, no file created on rejected `save()`, and no path/value/detail leaked into the exception message.
- **Actual outcome:** All four passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_speech_engine.py`; `build/build.out` (exit 0).

### UAT-S9-P1-10: Legacy `stt.env` isolation, defaults, and engine labels

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-37` AC2/AC4 (config seam)
- **Preconditions and data:** Isolated `tmp_path` files (`speech-engine`, `stt.env`, `legacy.env`, symlinked regular dotfile, directories named `stt.env`/`legacy.env`).
- **Steps:**
  1. Run `test_defaults_local_when_no_engine_or_server_files_exist`, `test_defaults_remote_when_own_stt_env_exists`, `test_defaults_remote_when_legacy_stt_env_exists`, `test_defaults_ignore_directory_named_like_server_file`, `test_defaults_follow_regular_file_symlink_for_legacy_detection`, `test_default_server_paths_are_read_at_call_time`, `test_save_and_load_round_trip_without_mutating_server_files`, `test_save_uses_config_file_when_path_omitted`, and `test_labels_use_expected_user_facing_copy`.
- **Expected observable outcome:** Fresh install defaults `local`; existing regular file or symlinked `stt.env`/legacy defaults `remote`; directories ignored; switching `local`↔`remote` leaves `stt.env` and `legacy.env` bytes identical; `label("local")` is `"English (Local TinyASR)"` without `"en-ru-uk"`.
- **Actual outcome:** All nine passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_speech_engine.py`; `build/build.out` (exit 0).

### UAT-S9-P1-11: No auto-download, Phase 0 hashes, no `tinylid`, private temp/stat guards, and external deletion

- **Linked criterion:** `SEC-020`, `SEC-021`, `SEC-023`; `STORY-SAYSO-36` AC1/AC2/AC4/AC6/AC7 (downloader seam)
- **Preconditions and data:** Temp private cache, fake opener recording calls/timeouts/temp modes, POSIX symlink/hardlink/`0o664`/wrong-UID fixtures.
- **Steps:**
  1. Run `test_pinned_assets_match_phase0_and_exclude_tinylid`, `test_init_and_snapshot_never_download_or_hash`, `test_explicit_download_verifies_writes_private_atomic_and_reports_progress`, `test_validate_file_rejects_symlink_hardlink_mode_and_wrong_owner`, and `test_external_deletion_and_mark_invalid`.
- **Expected observable outcome:** Pinned commit/host/sizes/SHA-256s match `agents/tank/sprint9_phase0.md` exactly; `tinylid` absent; init/`snapshot()` perform zero HTTP calls and zero hashing; explicit download uses timeout `15.0s`, `0o600` temp files, atomic commit, accurate byte progress; `validate_file` rejects symlink, hardlink, `0o664`, and wrong UID; external deletion switches to `uncached` and `mark_invalid()` switches to `error` / `MISSING_OR_DAMAGED`.
- **Actual outcome:** All five passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_local_models.py`; `build/build.out` (exit 0).

### UAT-S9-P1-12: 16 kHz mono PCM16 mic error, framing, and `engine_kind`

- **Linked criterion:** `STORY-SAYSO-35` AC4 (audio seam only); `ADR-0027`
- **Preconditions and data:** Offscreen Qt (`QGuiApplication`), mocked `QMediaDevices`/`QAudioSource` (no hardware).
- **Steps:**
  1. Run `test_audio.py` tests inside the targeted pytest run (including QA-added `test_null_microphone_raises_exact_16khz_error_message`).
  2. Note: `tests/test_stt_stream.py::TestHelpers::test_engine_kind_is_remote` was verified by diff inspection and Neo's `S9-1.1` run (not re-run because `sayso/stt_stream.py` is unchanged since `S9-1.1`).
- **Expected observable outcome:** `pcm_format()` defaults to 24 kHz and supports 16 kHz mono PCM16; non-positive rates and invalid/odd frame sizes raise `ValueError`; unsupported and null mics at 16 kHz raise exact `OSError("No microphone supporting 16 kHz mono PCM16 is available.")` without calling `source_factory`; 24 kHz error preserved; 16 kHz frame size is `2560` bytes (80 ms); rate survives `refresh()`.
- **Actual outcome:** All 9 `test_audio.py` cases passed in the 108-pass run; `engine_kind = "remote"` confirmed in `git diff sayso/stt_stream.py`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_audio.py`, `git diff sayso/stt_stream.py`; `build/build.out` (exit 0).

### UAT-S9-P1-13: OS edge boundary & static hygiene check

- **Linked criterion:** Sprint 9 hard boundaries; `docs/SDLC.md`
- **Preconditions and data:** Current working tree (`git diff --name-only`).
- **Steps:**
  1. Check `git diff --name-only` confirms none of `ibus_engine.py`, `field_replace.py`, `win/text_entry.py`, `win/replacer.py`, `linux/host.py`, `win/host.py`, `portal_shortcut.py`, or `win_hotkey.py` were modified.
  2. Run `bobp make lint`.
- **Expected observable outcome:** Zero OS edge modules touched; `ruff check`, `ruff format --check`, `vulture`, `bandit`, and `pylint duplicate-code` pass with exit 0; no C-or-worse Radon complexity introduced in Phase 1 files.
- **Actual outcome:** Zero OS edge modules modified; `bobp make lint` exited 0 (`All checks passed!`, `194 files already formatted`, `10.00/10` duplicate-code, zero Bandit findings); all Phase 1 functions are Radon grade A or B (`_verify_gzip_fd` B(10), `_write_verified` B(10)). Note for Switch: `sayso/local_models.py:450` carries `# noqa: S310` for ruff while Bandit ran cleanly.
- **Verdict:** PASS
- **Evidence / issue:** `build/build.out` (lint exit 0, 15:51:00).

## Deferred to Later Sprint 9 Phases (Not Verified Here)

- `STORY-SAYSO-35` AC4 failure sound cue, `"Mic on"` suppression, and UI error display (Phase 3/4 runtime/UI wiring).
- `STORY-SAYSO-36` AC1/AC2/AC3/AC5/AC7 launch/hotkey non-download, Main/Settings/TUI calm prompts, progress, Cancel, quit shutdown, and `notification_text._KNOWN` mappings (Phase 3/4).
- `STORY-SAYSO-37` AC1/AC3/AC6 Settings UI controls, warning suppression in Local mode, mid-dictation engine switch applying next dictation (Phase 4).
- Windows `win_amd64` / Python 3.14 execution: **built, not verified on Windows**.

## Results and Handoff

- **Passed / failed / blocked:** `13 passed / 0 failed / 0 blocked` (`UAT-S9-P1-01`..`UAT-S9-P1-13`); targeted suite: `108 passed, 1 skipped, 1075 deselected in 3.21s` (skip is Windows-only path test); `bobp make lint`: PASS (`10.00/10`).
- **Open issues and impact:** None blocking Phase 1. Minor notes for Switch/Morpheus: (1) `LocalModelManager(cache_path=...)` expects an already-resolved path (production uses `cache_path=None` → `cache_dir("tinyasr")`); (2) `sayso/local_models.py:450` `# noqa: S310` noted for `S9-2.2`; (3) Windows `win_amd64` unverified.
- **Overall verdict:** **PASS** (Phase 1 core-seam slice; UI/runtime/notification criteria remain pending Phases 3–5).
- **Handoff evidence:** `docs/sprints/UAT_PLAN_SPRINT9.md`; `build/build.out` (test-q + lint exit 0); QA regression additions in `tests/test_local_models.py`, `tests/test_speech_engine.py`, `tests/test_audio.py`. Next gate: `@Switch *sec review S9-2.2`.

---

## Phase 3 Slice (`S9-4.1`: `phase-3-tinyasr-runtime` + `SEC-025`)

- **Stories / criteria:** `STORY-SAYSO-35` AC1–AC5, `STORY-SAYSO-36` AC6–AC7, `STORY-SAYSO-38` AC1–AC6, `STORY-SAYSO-39` AC1–AC4/AC6 (runtime/core slice), `SEC-022`, `SEC-023`, `SEC-025`
- **Date / tester:** 2026-12-31 / Trin (`*qa`)
- **Environment and build:** Linux x86_64 (`main`, uncommitted Phase 0 + 1 + 3 working tree), Python `3.15.3`; zero live network, mic, clipboard, or provider calls. Windows `win_amd64`: **built, not verified on Windows**.
- **Scope note:** Qt QML (`Main.qml`, `Settings.qml`), `SettingsDraft`, `AppPresentation`, and `sayso tui` belong to Phase 5 (`phase-5-ui-tui-settings`) and are **not** claimed verified here.

### UAT-S9-P3-01: Warm model reuse and same-size/same-mtime swap invalidation

- **Linked criterion:** `SEC-022`; `STORY-SAYSO-36` AC6/AC7
- **Preconditions and data:** Temp private cache (`0o700`), synthetic assets, fake `open_model`; replacement inode with identical bytes, size, and `st_mtime_ns`.
- **Steps:** Run `tests/test_tiny_asr_stream.py::test_engine_reuses_warm_model_and_invalidates_on_same_size_mtime_swap` and `::test_engine_rejects_tampered_or_symlinked_cache_and_marks_invalid`.
- **Expected observable outcome:** Second `ensure_loaded()` reuses exact model instance (1 load); inode swap with identical size/`mtime_ns` triggers reload (2 loads); tampered file and symlink trigger `ModelInvalidError` and `mark_invalid(MISSING_OR_DAMAGED)` with zero `open_model` calls.
- **Actual outcome:** Passed inside the Phase 3 targeted pytest run (396 passed).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tiny_asr_stream.py`.

### UAT-S9-P3-02: `LocalAsrEngine.close()` during slow load

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-38` AC6
- **Preconditions and data:** Blocking fake `open_model` paused on a `threading.Event`.
- **Steps:** Run `tests/test_tiny_asr_stream.py::test_engine_close_does_not_block_on_slow_load`.
- **Expected observable outcome:** `close()` returns within `0.5s` while `open_model` is still blocked; when released, loader raises `ModelLoadError` and discards the model.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tiny_asr_stream.py`.

### UAT-S9-P3-03: Oversized and control-char `Partial` draft sanitization

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-38` AC2
- **Preconditions and data:** Synthetic `FakePartial` containing `\x00`, `\x07`, `\x1b`, `\x7f`, `\t`, `\n`, and 5000 `'z'` chars.
- **Steps:** Run `tests/test_tiny_asr_stream.py::test_stream_caps_and_strips_control_chars_from_partial_drafts`.
- **Expected observable outcome:** Draft capped at `MAX_DRAFT_CHARS` (4000); C0 control chars except `\t`/`\n` and DEL stripped; `\t` and `\n` preserved.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tiny_asr_stream.py`.

### UAT-S9-P3-04: Hold-to-talk release during model load

- **Linked criterion:** `STORY-SAYSO-38` AC5
- **Preconditions and data:** Blocking `open_model` while `TinyAsrStream` is in `STATE_RECORDING` with `connected == False` and `level == 0.0`.
- **Steps:** Run `tests/test_tiny_asr_stream.py::test_release_while_loading_stays_silent_with_no_ready_or_words`.
- **Expected observable outcome:** Calling `stop()` during load suppresses `model.stream()`, `on_open`, `on_close`, `on_fail`, and all output words; ends `STATE_STOPPED` with `last_error is None`.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tiny_asr_stream.py`.

### UAT-S9-P3-05: 5-minute limit flush, Hold held, Cleanup, and private wording

- **Linked criterion:** `STORY-SAYSO-38` AC4; `STORY-SAYSO-39` AC1/AC4
- **Preconditions and data:** Fake `StreamLimitError` after `Partial("um hello")` and `Commit("hello")`, with `finish()` yielding `Commit("world.")`; `Dictation` + `CleanupMode` (`Replacement.SENT`); private-field variant.
- **Steps:** Run `test_stream_limit_error_flushes_words_sets_flags_and_plays_fail_cue`, `test_attaches_on_partial_and_honors_words_confirmed_and_private_limit`, and QA-added `tests/test_runtime_local.py::test_local_limit_flushes_to_cleanup_without_draft_dup_and_hold_release_is_noop`.
- **Expected observable outcome:** Capture killed, words flushed (`words_confirmed=True`, `limit_reached=True`), `on_fail` played, `mic_on=False`, `dictation.stop()` (Hold release) is a harmless no-op, Cleanup runs once with `"hello world. "` (no `"um hello"` draft duplication), normal error is `LIMIT_REACHED`, and private error is `LIMIT_REACHED_PRIVATE` (no `"Any spoken words were kept"`).
- **Actual outcome:** Passed (all 3 tests green; `test_local_limit_flushes...` passed in `12 passed, 1 failed` rerun after fixing test fixture `Replacement.SENT`).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tiny_asr_stream.py`, `tests/test_dictation.py`, `tests/test_runtime_local.py`.

### UAT-S9-P3-06: Mid-phrase password draft suppression with empty `words` queue (`SEC-022`)

- **Linked criterion:** `SEC-022`; `STORY-SAYSO-38` AC2; `STORY-SAYSO-39` AC4
- **Preconditions and data:** `CleanupMode` with empty `session.words` queue; `entry.private_field` toggled `False -> True` after `set_draft("pending phrase")`.
- **Steps:** Run `tests/test_cleanup_mode.py::test_draft_syncs_outside_words_loop_and_withholds_in_private_field` and `::test_words_confirmed_false_fail_never_bypasses_overflow_or_private`.
- **Expected observable outcome:** Draft syncs to `transcript.draft` (never `text`/`commit_passage`/LLM) while non-private; toggling `private_field = True` with empty `words` queue clears `session._draft` and `transcript.draft`, suppresses output, and calls `on_failed` once only; `overflow` and `private` guards remain enforced when `failed=False`.
- **Actual outcome:** Passed (after resetting `entry.private_field = False` before the appended `shutdown()` subcase in QA test).
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_cleanup_mode.py`.

### UAT-S9-P3-07: Late `set_draft` after `finish()` and `shutdown()`

- **Linked criterion:** `SEC-022`; `STORY-SAYSO-38` AC2/AC6
- **Preconditions and data:** `CleanupMode` sessions closed via `finish()` and via `shutdown()` (QA-added subcase).
- **Steps:** Run `tests/test_cleanup_mode.py::test_draft_syncs_outside_words_loop_and_withholds_in_private_field`.
- **Expected observable outcome:** `finish()` and `shutdown()` both mark `session.closed = True` and clear `transcript.draft`; subsequent `session.set_draft(...)` is a no-op.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_cleanup_mode.py`.

### UAT-S9-P3-08: `Transcript.draft` separation and `LOADING_LOCAL` controller state

- **Linked criterion:** `ADR-0029`; `STORY-SAYSO-38` AC1/AC2
- **Preconditions and data:** `Transcript` and `state_view()` unit tests.
- **Steps:** Run `tests/test_transcript.py::TestTranscript::test_draft_is_separate_and_clears_on_replace_and_clear` and `tests/test_controller.py::test_state_view_shows_loading_local_distinct_from_connecting`.
- **Expected observable outcome:** `draft` never mutates `text` and clears on `replace()` (even when empty) and `clear()`; `state_view(..., engine_kind="local")` shows `"Loading…"` with `listening=False` (distinct from `"Connecting…"`).
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_transcript.py`, `tests/test_controller.py`.

### UAT-S9-P3-09: Exact `notification_text._KNOWN` entries (no `"speech server"` fallthrough)

- **Linked criterion:** `SEC-023`; `STORY-SAYSO-37` AC7; `STORY-SAYSO-38` AC4
- **Preconditions and data:** `safe_status(msg, "problem")` tested on all 8 exact Local/mic strings (including both `LIMIT_REACHED` and `LIMIT_REACHED_PRIVATE` verbatim) plus `speech_engine.load()` errors (`must be 'local' or 'remote'`, `is not UTF-8 text`, `is over 64 characters; shorten it`, and QA-added `cannot be read (PermissionError)` / `(IsADirectoryError)`).
- **Steps:** Run `bobp make test-q ARGS="-k 'test_draft_syncs_outside_words_loop or test_local_cleanup_off or test_local_limit_flushes or test_local_prompt_and_fix or test_notifications'"`.
- **Expected observable outcome:** Every error produced by Local TinyASR or `speech_engine.load()` maps to a known non-server message (direct `Settings` message for engine errors, verbatim message for Local/16 kHz errors), never containing `"speech server"`.
- **Actual outcome:** **PASS (re-verified after Neo round-1 fix).** All 8 Local/mic strings (including both `LIMIT_REACHED` and `LIMIT_REACHED_PRIVATE` verbatim), the 3 static `speech_engine` strings, and `"Speech engine setting cannot be read (PermissionError)."` / `"(IsADirectoryError)."` map cleanly via `_KNOWN` and strict `_ENGINE_READ_ERROR.fullmatch()` (`sayso/notification_text.py:16-18,66-67`) to static `_ENGINE_UNREADABLE = "Speech engine setting could not be read. Open Settings."` without `"speech server"` fallthrough. Near-miss / injection strings (`(SECRET detail)`, trailing `\n`, trailing `extra`, empty `()`) are rejected by `fullmatch()` without echoing dynamic text.
- **Verdict:** **PASS**
- **Evidence / issue:** `tests/test_notifications.py` (`9 passed in 0.10s`, exit 0); `bobp make lint` (`10.00/10`, exit 0). Note: `tests/test_notifications.py` was not matched by the task selector `-k 'notification_text'`, so Trin ran it explicitly.

### UAT-S9-P3-10: Zero network with Cleanup off and draft excluded from target app

- **Linked criterion:** `STORY-SAYSO-35` AC2; `STORY-SAYSO-39` AC3
- **Preconditions and data:** `socket.create_connection` and `urllib.request.urlopen` poisoned to raise `AssertionError`; `TinyAsrStream` + `Dictation` + `CleanupMode(enabled=False)`.
- **Steps:** Run QA-added `tests/test_runtime_local.py::test_local_cleanup_off_makes_zero_network_calls_and_keeps_draft_out_of_app`.
- **Expected observable outcome:** Zero network calls; `entry.commit_passage` receives `"final phrase. "` only (no `"draft only"`); `transcript.draft == ""`; Cleanup LLM untouched.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_runtime_local.py`.

### UAT-S9-P3-11: `prompt` and `fix` commands end-to-end on Local TinyASR

- **Linked criterion:** `STORY-SAYSO-39` AC2
- **Preconditions and data:** Two consecutive `TinyAsrStream` dictations via `Dictation` + `CleanupMode(enabled=True)`: (1) `Partial("prompt bad")` + flush `Commit("prompt say hi")`, (2) flush `Commit("fix hi to hello")`.
- **Steps:** Run QA-added `tests/test_runtime_local.py::test_local_prompt_and_fix_commands_end_to_end`.
- **Expected observable outcome:** `prompt` strips trigger and calls LLM with `"say hi"` only (no `"prompt bad"` draft duplication); `fix` runs locally with zero LLM calls and zero queued jobs.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_runtime_local.py`.

### UAT-S9-P3-12: Queued start during flush, calm uncached `setup_notice`, and shutdown order

- **Linked criterion:** `STORY-SAYSO-36` AC1/AC2; `STORY-SAYSO-38` AC5/AC6
- **Preconditions and data:** `Dictation` and `create_runtime` unit tests.
- **Steps:** Run `tests/test_dictation.py` (incl. `test_mic_reopens_only_after_previous_connection_has_closed`, `test_hold_release_cancels_start_queued_behind_closing_stream`, `test_setup_notice_keeps_mic_off_calmly_without_error_or_fail_cue`) and `tests/test_runtime_local.py::test_create_runtime_local_uncached_is_calm_and_close_cancels_then_closes`.
- **Expected observable outcome:** New start queues behind closing stream (no overlap); uncached Local stays `mic_on=False` with `last_error=None` and no failure cue; `Runtime.close()` cancels downloads before closing `LocalAsrEngine`.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_dictation.py`, `tests/test_runtime_local.py`.

### UAT-S9-P3-13: Unchanged Remote Kyutai, `SEC-025` `IncompleteRead`, and `open_model` isolation

- **Linked criterion:** `STORY-SAYSO-39` AC6; `ADR-0027`; `ADR-0028`; `SEC-025`
- **Preconditions and data:** `stream_factory` dynamic toggle, `StreamingSTT` tests, `test_incomplete_read_sets_error_and_cleans_temp`, `test_open_model_passes_explicit_paths_and_offline_true`.
- **Steps:** Run `tests/test_runtime_local.py::test_stream_factory_selects_local_16khz_or_remote_24khz_dynamically`, `tests/test_tiny_asr_stream.py::test_open_model_passes_explicit_paths_and_offline_true`, and inspect `tests/test_local_models.py::test_incomplete_read_sets_error_and_cleans_temp` (verified by Neo `S9-3.1` 66 pass + source inspection at `sayso/local_models.py:426`).
- **Expected observable outcome:** Remote selects `StreamingSTT` with default 24 kHz `audio.open_capture()`; `_open_model` passes explicit `Path` args + `offline=True`; `http.client.IncompleteRead` sets `DOWNLOAD_FAILED`, fires `on_fail`, logs type only, and cleans temp file.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_runtime_local.py`, `tests/test_tiny_asr_stream.py`, `sayso/local_models.py:426`, `tests/test_local_models.py:713-740`.

### UAT-S9-P3-14: OS edge boundary & static hygiene

- **Linked criterion:** Sprint 9 hard boundaries; `docs/SDLC.md`
- **Preconditions and data:** `git diff --name-only` and `bobp make lint`.
- **Steps:** Inspect `git diff --name-only` and run `bobp make lint` after test formatting adjustment.
- **Expected observable outcome:** Zero OS edge modules touched; `bobp make lint` exits 0 with zero Bandit findings and `10.00/10` duplicate-code score.
- **Actual outcome:** Zero OS edge modules modified; `bobp make lint` exited 0 (`All checks passed!`, `197 files already formatted`, `10.00/10`, zero Bandit findings). Note for Morpheus (`S9-4.3`): Radon grade C bumped/added in Phase 3 (report-only): `Dictation._activated C(12)`, `controller.state_view C(11)`, `CleanupMode.finish C(11)`; `tiny_asr_stream.py` is all A/B.
- **Verdict:** PASS
- **Evidence / issue:** `build/build.out` (lint exit 0, 16:03:44).

## Phase 3 Results and Handoff

- **Passed / failed / blocked:** `14 passed / 0 failed / 0 blocked` (`UAT-S9-P3-01`..`UAT-S9-P3-14`).
- **Test runs:**
  - `bobp make test-q ARGS="-k 'tiny_asr_stream or runtime or dictation or transcript or cleanup_mode or notification_text or prompt or fix'"` → `3 failed (QA fixture bugs, fixed), 396 passed, 808 deselected in 3.46s`; fixed subset passed in `12 passed, 1 failed` run (leaving only `test_notifications.py:57`).
  - `bobp make test-q ARGS="tests/test_notifications.py"` (after Neo round-1 fix + QA near-miss assertions) → `9 passed in 0.10s` (exit 0).
  - `bobp make lint` → PASS (`10.00/10`, 197 files formatted, 0 Bandit findings, exit 0).
- **Open issues and impact:** None blocking Phase 3. Non-blocking notes: (1) Radon grade C (report-only) for Morpheus `S9-4.3`: `Dictation._activated C(12)`, `controller.state_view C(11)`, `CleanupMode.finish C(11)`; `tiny_asr_stream.py` is all A/B; (2) UI/QML/TUI criteria remain pending Phase 5; (3) Windows `win_amd64` remains `"built, not verified on Windows"`.
- **Overall verdict:** **PASS** (Phase 3 core/runtime/privacy slice; UI/QML/TUI remain pending Phase 5).
- **Handoff evidence:** `docs/sprints/UAT_PLAN_SPRINT9.md`; `build/build.out` (lint 10.00/10 exit 0); `tests/test_notifications.py` (9 passed). Next gate: `@Switch *sec review S9-4.2`.

---

## Phase 5 Slice (`S9-6.1`: `phase-5-ui-tui-settings`)

- **Stories / criteria:** `STORY-SAYSO-36` AC1–AC3/AC7, `STORY-SAYSO-37` AC1–AC7, `STORY-SAYSO-38` AC2/AC4, `STORY-SAYSO-39` AC5, `SEC-022`, Smith Gate 1/2 carry-forwards
- **Date / tester:** 2026-12-31 / Trin (`*qa`)
- **Environment and build:** Linux x86_64 (`main`, uncommitted Phase 0 + 1 + 3 + 5 working tree), Python `3.15.3`, offscreen Qt Quick Controls Material & Textual pilot; zero live network, mic, clipboard, or provider calls. Windows `win_amd64`: **built, not verified on Windows**.

### UAT-S9-P5-01: Settings engine switch preserves `stt.env` and legacy key; warning follows engine

- **Linked criterion:** `STORY-SAYSO-37` AC1–AC4
- **Preconditions and data:** Sandboxed `settings_files` fixture (`tmp_path`) with `legacy.env = b"STT_API_KEY=old-secret\n"` and no `stt.env` or `speech-engine`; `tests/conftest.py` adds autouse `no_owner_speech_engine`.
- **Steps:** Run `tests/test_settings_draft.py` (`test_fresh_install_defaults_local_without_server_warning`, `test_switching_engine_preserves_stt_env_and_legacy_key_untouched`, `test_warning_updates_when_draft_toggles_between_local_and_remote`) and `tests/test_qt_settings.py::test_settings_editor_exposes_engine_and_saves_without_server_warning`.
- **Expected observable outcome:** Fresh install defaults `local` with no `"Speech server not set up"` warning; existing `legacy.env` defaults `remote`; toggling `remote` ↔ `local` writes only `speech-engine`, preserves `legacy.env` bytes and draft server values, and suppresses/restores the server warning dynamically.
- **Actual outcome:** Passed inside `123 passed, 1098 deselected in 11.89s`.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_settings_draft.py`, `tests/test_qt_settings.py`; `build/build.out` (exit 0).

### UAT-S9-P5-02: Locked/invalid `speech-engine` Save failure leaves every file untouched

- **Linked criterion:** `STORY-SAYSO-37` AC7
- **Preconditions and data:** Sandboxed `settings_files` with corrupt `b"\xff"` in `speech-engine`, both before open and modified after open.
- **Steps:** Run `tests/test_settings_draft.py::test_locked_or_invalid_engine_blocks_edit_without_touching_files`.
- **Expected observable outcome:** `engine` locked with warning; unchanged locked save leaves corrupt file untouched; editing `engine` raises `ValueError` and writes neither `speech-engine` nor `rules.txt`.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_settings_draft.py`; `build/build.out` (exit 0).

### UAT-S9-P5-03: Settings QML layout, `"Cleanup models"` heading, and download survives dialog close

- **Linked criterion:** `STORY-SAYSO-36` AC2/AC3; `STORY-SAYSO-37` AC1; Smith carry-forward
- **Preconditions and data:** Offscreen `AppSession` + mocked `local_models` (`uncached` → `downloading` → `error`).
- **Steps:** Run `tests/test_qt_settings.py::test_settings_qml_speech_engine_cleanup_models_and_download_survives_close`.
- **Expected observable outcome:** `"Speech engine"` and `"Cleanup models"` headings present (`Text.PlainText`); explicit Download triggers `start_download()`; progress/MiB/Cancel visible while downloading; closing Settings calls `editor.cancel()` only (`models.cancel` not called); re-opening and clicking Cancel triggers `models.cancel()`; switching to Remote hides local section and preserves `serverAddress` across toggles.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_qt_settings.py`, `sayso/ui/qml/Settings.qml:33`; `build/build.out` (exit 0).

### UAT-S9-P5-04: Main window calm uncached prompt, Download/Cancel, and no auto-download

- **Linked criterion:** `STORY-SAYSO-36` AC1–AC3; Smith carry-forward
- **Preconditions and data:** Offscreen `AppSession` with `local_models` in `uncached`, `downloading`, `error`, and `ready`.
- **Steps:** Run `tests/test_qt_layout.py::test_local_uncached_prompt_download_cancel_and_plain_draft` and inspect `Main.qml:282-326`.
- **Expected observable outcome:** `localModelRow` visible while Local and not `ready`, hidden when `ready`; footer tone is `"info"` (not red `"Mic not turned on"`); `start_download()`/`cancel()` fire only on explicit clicks; zero `"en-ru-uk"` copy; `Start` routes to `Dictation.start()` → `setup_notice()` (no auto-download).
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_qt_layout.py`, `sayso/ui/qml/Main.qml`; `build/build.out` (exit 0).

### UAT-S9-P5-05: Draft-only `outputCard` / `output-box` visibility and `CopyIntent` isolation

- **Linked criterion:** `STORY-SAYSO-38` AC2; `STORY-SAYSO-39` AC5; Smith carry-forward
- **Preconditions and data:** Empty `transcript.text` with non-empty `transcript.draft` in both `Main.qml` and `SaySoTui`; `AppPresentation.copy_recovery`.
- **Steps:** Run `test_local_uncached_prompt_download_cancel_and_plain_draft`, `test_draft_is_gated_on_privacy_bumps_revision_and_never_copies`, and `test_tui_draft_only_shows_output_box_and_hides_when_private`.
- **Expected observable outcome:** `outputCard` and `outputDraft` visible in Main with `copyOutput` disabled; `output-box` visible in TUI; `CopyIntent` returns finalized `transcript.text` only (never `draft`).
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_qt_layout.py`, `tests/test_presentation.py`, `tests/test_tui.py`.

### UAT-S9-P5-06: `private=True` blanks `PresentationState.draft` and bumps revision (`SEC-022`)

- **Linked criterion:** `SEC-022`; `STORY-SAYSO-38` AC2
- **Preconditions and data:** Non-empty `transcript.draft` followed by `presentation_private = True` across `AppPresentation`, `Main.qml`, and `SaySoTui`.
- **Steps:** Run `test_draft_is_gated_on_privacy_bumps_revision_and_never_copies`, `test_local_uncached_prompt_download_cancel_and_plain_draft`, and `test_tui_draft_only_shows_output_box_and_hides_when_private`.
- **Expected observable outcome:** `PresentationState.draft == ""`, `revision` increments, `Main.qml` `outputDraft` hides and clears, and TUI `output-box` hides with no draft text leaked.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_presentation.py`, `tests/test_qt_layout.py`, `tests/test_tui.py`.

### UAT-S9-P5-07: HTML and Rich-markup payloads render as literal plain text (`SEC-022`)

- **Linked criterion:** `SEC-022`; `STORY-SAYSO-38` AC2
- **Preconditions and data:** Dictated/error payloads `"<b>draft</b>"`, `"<b>broken</b>"`, `"<b>literal error</b>"`, `"[italic]live words[/italic]"`, `"[bold]bad model[/bold]"`.
- **Steps:** Run `test_local_uncached_prompt_download_cancel_and_plain_draft`, `test_settings_qml_speech_engine_cleanup_models_and_download_survives_close`, and `tests/test_tui.py`; audit `git grep -n "textFormat" sayso/ui/qml/Main.qml sayso/ui/qml/Settings.qml`.
- **Expected observable outcome:** All new QML labels (`localModelStatus`, `outputDraft`, `engineHeading`, `engineNote`, `settingsModelStatus`, `cleanupModelsHeading`, `settingsStatus`, plus existing `cleanupStatus`) explicitly declare `textFormat: Text.PlainText`; `tui/render.py` uses `Text(...)` / `text.append(...)` (never markup parsing); literal tag strings remain verbatim.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_qt_layout.py`, `tests/test_qt_settings.py`, `tests/test_tui.py`, `git grep` audit.

### UAT-S9-P5-08: Stale `"missing or damaged"` error clears on re-download `ready` and local loading copy

- **Linked criterion:** `STORY-SAYSO-36` AC7; `STORY-SAYSO-38` AC1
- **Preconditions and data:** `AppPresentation` with `dictation._error = MISSING_OR_DAMAGED` transitioning `error` → `ready`; loading state with `mic_on=True, connected=False, engine_kind="local"`.
- **Steps:** Run `tests/test_presentation.py::test_local_model_info_footer_download_cancel_and_clears_stale_error`.
- **Expected observable outcome:** Loading shows `"Loading…"` / `"Loading local speech model…"` (distinct from `"Connecting…"`); transitioning to `"ready"` clears `dictation._error` and `last_problem`, restoring `"ready"` footer tone.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_presentation.py`.

### UAT-S9-P5-09: TUI `[d]` download/cancel binding, Settings note, hidden when Remote/ready, no auto-download

- **Linked criterion:** `STORY-SAYSO-36` AC1–AC3; `STORY-SAYSO-39` AC5; Smith carry-forward
- **Preconditions and data:** Textual `run_test(size=(100, 40))` pilot with mocked `local_models` and sandboxed `speech-engine`.
- **Steps:** Run `tests/test_tui.py::TestApp::test_tui_download_binding_toggles_and_hides_when_remote_or_ready` and `status_text` tests; inspect `sayso/tui/app.py:102,118-134`.
- **Expected observable outcome:** Calm uncached prompt mentions `[d]` and `Settings` (no red style, no `en-ru-uk`); `d` starts download when uncached and cancels when downloading; `check_action("local_models", ())` is `False` and `d` is a no-op when `ready` or `remote`; `Space` routes only to `toggle_mic()` (no auto-download).
- **Actual outcome:** Passed. Note: `Space` while uncached was checked by code inspection (`action_toggle_mic` → `toggle_mic` → `Dictation.start` → `setup_notice`); no separate pilot keypress test added.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tui.py`, `sayso/tui/app.py`.

### UAT-S9-P5-10: 5-minute session limit visible in TUI `status_text`

- **Linked criterion:** `STORY-SAYSO-38` AC4; `STORY-SAYSO-39` AC5
- **Preconditions and data:** `core.dictation.last_error = LIMIT_REACHED` rendered via `render.status_text` and `SaySoTui`.
- **Steps:** Run `tests/test_tui.py` `LIMIT_REACHED` render check and `test_tui_shows_five_minute_limit_in_status`.
- **Expected observable outcome:** Exact `LIMIT_REACHED` text appears visibly in `#status`.
- **Actual outcome:** Passed.
- **Verdict:** PASS
- **Evidence / issue:** `tests/test_tui.py`.

### UAT-S9-P5-11: Typography, copy hygiene, and no `en-ru-uk` leaks (Smith carry-forwards)

- **Linked criterion:** Smith Gate 1/2 carry-forwards; `STORY-SAYSO-36` AC2
- **Preconditions and data:** `git grep -n "textFormat\|font.bold\|font.weight\|en-ru-uk" sayso/ui/qml/Main.qml sayso/ui/qml/Settings.qml sayso/tui/render.py`.
- **Steps:** Inspect grep output and Phase 5 QML/TUI diffs.
- **Expected observable outcome:** Zero `font.bold` or `font.weight` overrides added; zero `en-ru-uk` in user-facing copy; no extra timers or UI forks introduced.
- **Actual outcome:** Passed (`git grep` returned zero `font.bold`/`font.weight`/`en-ru-uk` lines; `Main.qml:25` preserves pre-existing `helperFont` using `window.font.weight`). Non-blocking DRY note for Morpheus (`S9-6.3`): `modelStatusText(model)` helper is duplicated in `Main.qml:35` and `Settings.qml:18`.
- **Verdict:** PASS
- **Evidence / issue:** `git grep` output; `git diff sayso/ui/qml/`.

### UAT-S9-P5-12: Test isolation (`conftest.py`), OS edge boundary, and lint/geometry reuse

- **Linked criterion:** Sprint 9 hard boundaries; `docs/SDLC.md`
- **Preconditions and data:** `git diff tests/conftest.py`, `git diff --name-only`, and Neo `S9-5.2` recorded lint/geometry evidence.
- **Steps:** Confirm `tests/conftest.py` isolates `sayso.speech_engine.CONFIG_FILE`; confirm zero OS edge modules modified; reuse Neo `S9-5.2` `bobp make lint` (`10.00/10`) and 11 geometry tests (no source/test edits made by Trin in `S9-6.1`).
- **Expected observable outcome:** Tests never read owner `speech-engine`; zero OS edge modules modified; lint and geometry pass.
- **Actual outcome:** Passed (`no_owner_speech_engine` autouse fixture added; zero OS edge files in `git diff --name-only`; Neo `S9-5.2` `83 passed incl. 11 geometry`, `bobp make lint 10.00/10`).
- **Verdict:** PASS
- **Evidence / issue:** `git diff tests/conftest.py`, `agents/CHAT.md` (`S9-5.2`).

## Phase 5 Results and Handoff

- **Passed / failed / blocked:** `12 passed / 0 failed / 0 blocked` (`UAT-S9-P5-01`..`UAT-S9-P5-12`).
- **Verification run:** `bobp make test-q ARGS="-k 'settings or presentation or qml or ui or tui'"` → `123 passed, 1098 deselected in 11.89s` (exit 0); reused unchanged Neo `S9-5.2` `bobp make lint` (`10.00/10`) and 11 geometry tests. Zero edits to `sayso/` or `tests/` by Trin in `S9-6.1`.
- **Open issues and impact:** None blocking Phase 5. Non-blocking notes: (1) `modelStatusText(model)` duplicated in `Main.qml:35` and `Settings.qml:18` (for Morpheus `S9-6.3`); (2) live desktop/mic/Windows `win_amd64` acceptance remains pending (`"built, not verified on Windows"`).
- **Overall verdict:** **PASS** (Phase 5 automated offscreen Qt/TUI slice).
- **Handoff evidence:** `docs/sprints/UAT_PLAN_SPRINT9.md`; `build/build.out` (123 passed, exit 0). Next gate: `@Switch *sec review S9-6.2`.
