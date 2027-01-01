# SEC-021: `urllib.request` redirect/downgrade, wall-clock deadline, gzip-bomb, and attempt-race gaps in `local_models.py`

- **Severity:** Medium — Default `urllib.request` follows arbitrary cross-host/HTTPS→HTTP redirects, lacks a total transfer deadline, imposes no byte cap, and naive `gzip` decompression risks disk/memory exhaustion (DoS); overlapping cancel/retry workers could race on cache temp files.
- **Status:** Fixed
- **Verdict:** No blocking findings
- **Date / author:** 2026-12-31 / Switch
- **Affected:** `docs/sprints/ARCH_SPRINT9.md` §4 Flow A, §5, §6; `docs/DECISIONS.md` (`ADR-0028`); future `sayso/local_models.py`
- **Class / reference:** CWE-918 (SSRF-style redirect), CWE-319 (Cleartext downgrade), CWE-409 (Improper Handling of Highly Compressed Data), CWE-400 (Uncontrolled Resource Consumption)

## Next Action

| Who | Does what | By / trigger |
|---|---|---|
| Neo | ~~Implement `local_models.py` with HTTPS-only custom opener, redirect handler, default TLS, byte cap + wall-clock deadline, bounded chunked gzip decompression, lock+generation-guarded worker, and unique `mkstemp` (`0o600`)~~ **Done in `S9-1.2` and verified in `S9-2.2`.** | Phase 1 complete |
| Trin | ~~Add fake-transport unit tests for cross-host redirect, HTTPS→HTTP downgrade, slow-drip/deadline, oversized `Content-Length`/body, gzip bomb, SHA-256 mismatch, and cancel+immediate-retry race~~ **Done in `S9-2.1` (`UAT-S9-P1-01`..`07`, `11`).** | Phase 2 QA complete |
| Switch | ~~Inspect `local_models.py` and test evidence in Phase 5a review~~ **Verified in `S9-2.2` (`agents/switch/reviews/sprint9.md`); `# noqa: S310` at line 450 accepted.** | Fixed |

## Evidence

- **Reproduce / detect:** `docs/sprints/ARCH_SPRINT9.md` §6 ("verify whether redirects stay on pinned GitHub hosts (`raw.githubusercontent.com` only, or refuse unexpected redirects)") and `ADR-0028` ("Small stdlib downloader (`urllib.request` + `hashlib` + `tempfile` + `os.replace`)").
- **Observed:** Redirect policy is phrased as an open verification item rather than a committed refusal. Stdlib `urllib.request.urlopen()` follows 3xx across hosts and schemes by default, and its socket timeout resets on every received byte.
- **Confidence:** High — documented behavior of Python stdlib `urllib.request` and `gzip`.

## Impact and Reachability

Reachable only when the user explicitly clicks **Download models (~34 MiB)** or presses `d` in `sayso tui`. SHA-256 verification before `os.replace` blocks poisoned model commits, but without transport/size/decompression/race limits a MITM, unexpected redirect, proxy error, or stalled endpoint can probe non-allowlisted hosts, downgrade to cleartext, exhaust RAM/disk, hang a worker indefinitely, or clobber a newer download attempt.

## Recommendation

- **Fix:**
  1. Build a dedicated `urllib.request.OpenerDirector` allowing `HTTPSHandler` (default verified SSL context) only; disable `FileHandler`/`FTPHandler`/`HTTPHandler`.
  2. Use a strict `HTTPRedirectHandler` rejecting any 3xx (preferred, since `raw.githubusercontent.com` serves 200 directly) or restricting every hop to `scheme == "https"` and `hostname == "raw.githubusercontent.com"` (max 3 hops).
  3. Enforce `Content-Length` (if present) **and** a counted 64 KiB read loop against pinned exact compressed byte caps, plus a wall-clock deadline per file in addition to the 15 s socket timeout.
  4. If `tinyasr` requires decompressed files, decompress via bounded streaming chunks (`zlib.decompressobj` / `GzipFile.read(65536)`) checking cumulative output bytes against pinned decompressed caps (never `gzip.decompress()`); reject trailing bytes.
  5. Serialize workers via a lock and generation token; use unique `tempfile.mkstemp(prefix=".sayso-dl-", dir=cache)` (`0o600`) per attempt; unlink own temp path in `finally`; never blindly unlink symlinked leftover `.sayso-dl-*` files.
- **Verify:** Unit tests covering each failure case above with fake transport and zero live network calls.
- **Alternatives rejected:** Adding a third-party HTTP library (unnecessary dependency expansion).

## Risk Acceptance

Not accepted.
