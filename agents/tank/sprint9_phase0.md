# Sprint 9 Phase 0 — SDLC Bootstrap & `tinyasr` Supply-Chain Report (`S9-0.1`)

- **Date:** 2026-12-31
- **Author:** Tank (`*devops`)
- **Task:** `S9-0.1` (`STORY-SAYSO-35` AC3, `ADR-0026`, `ADR-0028`, `SEC-020`, `SEC-007`, `ARCH_SPRINT9.md` §7)
- **Branch:** `main` (no commit, push, desktop install, or release)
- **Host verified:** Linux x86_64, Python `3.15.3` (`venv/bin/python`), `cargo`/`rustc`/`ffmpeg`/`pip-audit` all **absent**

## Summary Verdict

- **Install & import on Python 3.15.3:** **PASS.** `bobp make setup` installed prebuilt `tinyasr-0.3.0-cp312-abi3-manylinux_2_28_x86_64.whl` and transitive dep `av-19.1.0-cp312-abi3-manylinux_2_28_x86_64.whl` with zero Rust, Cargo, or system FFmpeg binary. `import tinyasr` succeeds.
- **Upstream hash cross-check (`SEC-020`):** **PASS — 100% MATCH.** Both `en-ru-uk.tzf.gz` and `silero_vad.onnx.gz` match `tinyasr/models.json`, GitHub Git tree blob sizes/SHA-1s, and streamed raw HTTPS bytes from `dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`. Decompressed `silero_vad.onnx` also matches the Silero VAD v6.3 SHA-256 cited in `NOTICE.md`.
- **`ADR-0028` / `offline=True` compatibility:** **NO contradiction** (with concrete Neo implementation guidance below: pass **explicit `Path` objects + `offline=True`** because model IDs look in `~/.cache/tinyasr`, not SaySo's cache dir, and enforce a decompressed byte cap because `tinyasr._models._read()` calls unbounded `GzipFile.read()`).
- **Package wheel check:** **PASS.** `bobp make package` produced `build/package/sayso-0.9.0-py3-none-any.whl` (`835597` bytes, `119` entries) with `Requires-Python: >=3.12`, `Requires-Dist: tinyasr<0.4,>=0.3`, and **zero** model weights or native binaries.
- **Windows `win_amd64` / Python 3.14:** **Not verified on Windows** (pending owner verification).
- **Notable surprises surfaced:**
  1. **Transitive dependency `av==19.1.0` (`29.6 MB` wheel / `111,946,281` bytes installed):** PyAV bundles FFmpeg shared libraries (including `libx264` and `libx265`) inside `av.libs/` even though SaySo only uses `Model.stream()` (never `Model.transcribe()`). No system `ffmpeg` binary is required, but install footprint increases substantially.
  2. **Stale `sayso-0.8.0.dist-info` in `venv/`:** During `bobp make setup`, pip printed `Found existing installation: sayso 0.9.0` followed by `Successfully installed av-19.1.0 sayso-0.8.0 tinyasr-0.3.0`. Both `sayso-0.8.0.dist-info` and `sayso-0.9.0.dist-info` exist in `venv/lib/python3.15/site-packages/`; `import sayso` resolves to repo `/var/home/drusifer/Projects/sayso/sayso/__init__.py` (`0.9.0`).

---

## 1. Changes Made

- [pyproject.toml](../../pyproject.toml): `requires-python = ">=3.12"` (was `">=3.11"`); added core dependency `"tinyasr>=0.3,<0.4"` with comment noting `SEC-007` pre-1.0 cap, `GPL-3.0-or-later`, and `cp312-abi3` wheels. `[tool.ruff] target-version = "py310"` left untouched (noted as minor lag).
- [docs/SDLC.md](../../docs/SDLC.md): Updated runtime floor, `tinyasr` wheel platforms, license summary (including `av` transitive dep), cache path, no-Rust/no-system-FFmpeg note, pre-existing security-scan gaps, Sprint 9 known gaps, and `Last verified` footer.
- No `sayso/*.py`, `.githooks/pre-commit`, or `Makefile` security targets modified.

---

## 2. `tinyasr==0.3.0` Wheel Provenance & Metadata (`SEC-020`)

### PyPI Artifacts (`https://pypi.org/pypi/tinyasr/0.3.0/json`)
- `Requires-Python`: `>=3.12`
- `License-Expression`: `GPL-3.0-or-later`
- `Requires-Dist`: `av>=19.0.2,<20`, `platformdirs>=4,<5`
- `project_urls`: `None` in PyPI JSON
- `Generator`: `maturin (1.16.0)`
- `Tag` (Linux): `cp312-abi3-manylinux_2_28_x86_64`

| Artifact | Size (bytes) | SHA-256 | Yanked |
|---|---:|---|---|
| `tinyasr-0.3.0-cp312-abi3-manylinux_2_28_x86_64.whl` | `816968` | `76ff770b849181de54faab8fc6520080b58b8f37b24f51893afcb402309cc69d` | `False` |
| `tinyasr-0.3.0-cp312-abi3-win_amd64.whl` | `761627` | `d0388b7088d993ab2a42d431bc21762f119164fe6dbcc00acc348b15a18d2a9f` | `False` |
| `tinyasr-0.3.0-cp312-abi3-macosx_14_0_arm64.whl` | `665207` | `09a74b0a32a5ac468a48686b6d706860377ca2a82c6c64d52c65178ab8105907` | `False` |
| `tinyasr-0.3.0.tar.gz` | `796701` | `f8ee595559ce0f1f31f306cd034729702e20e52aca6d21ef5a403d64b86402ec` | `False` |

Upload timestamp (Linux wheel): `2026-12-31T16:06:23.591219Z`.

**Installed-bytes verification:** Downloaded `tinyasr-0.3.0-cp312-abi3-manylinux_2_28_x86_64.whl` in memory, confirmed exact length (`816968`) and SHA-256 match against PyPI JSON, and confirmed byte-for-byte equality with installed `tinyasr/_native.abi3.so` and `tinyasr/models.json`.

### Installed File Inventory (21 files, `1,781,255` bytes total)
- `../../../bin/tinyasr` (`191` bytes; entry point `tinyasr=tinyasr.cli:main`)
- `tinyasr/__init__.py` (`5508` bytes)
- `tinyasr/_audio.py` (`2891` bytes; imports `av`, only used by `Model.transcribe()`)
- `tinyasr/_models.py` (`3519` bytes)
- `tinyasr/_native.abi3.so` (`1656424` bytes; SHA-256 `baf3b8c922fc7b7624ddf71cbb54d1d4d65ef6a550cbaa356b8bb202921fb32a`)
- `tinyasr/cli.py` (`4376` bytes)
- `tinyasr/models.json` (`10812` bytes)
- `tinyasr-0.3.0.dist-info/`: `INSTALLER`, `METADATA`, `RECORD`, `WHEEL`, `entry_points.txt`, and `licenses/` (`LICENSE`, `LICENSE-SILERO`, `NOTICE.md`, `THIRD_PARTY_LICENSES`, `vendor/tinyasr/LICENSE`)
- 4 `.pyc` files under `tinyasr/__pycache__/`

No model weights or bundled media files exist inside the `tinyasr` wheel.

### Native Binary Dynamic Linkage (`ldd tinyasr/_native.abi3.so`)
Only standard system/glibc libraries:
- `linux-vdso.so.1`
- `libgcc_s.so.1 => /lib64/libgcc_s.so.1`
- `libpthread.so.0 => /lib64/libpthread.so.0`
- `libm.so.6 => /lib64/libm.so.6`
- `libdl.so.2 => /lib64/libdl.so.2`
- `libc.so.6 => /lib64/libc.so.6`
- `/lib64/ld-linux-x86-64.so.2`

### Licenses in `tinyasr-0.3.0.dist-info/licenses/`
| File | License | Scope |
|---|---|---|
| `LICENSE` (`35149` bytes) | `GPL-3.0-or-later` | `tinyasr` Python package and native binding (compatible with SaySo `GPL-3.0-only`) |
| `vendor/tinyasr/LICENSE` (`11358` bytes) | `Apache-2.0` | Upstream `dkaraush/tinyasr` Rust core & models (training data primarily ESPnet YODAS v3, CC BY 3.0 per `NOTICE.md`) |
| `LICENSE-SILERO` (`1075` bytes) | `MIT` | Silero VAD v6.3 (`snakers4/silero-vad@63d4a2a7bfce8cd9bb39ed8fa0afcb5236d73e01`) |
| `THIRD_PARTY_LICENSES` (`1777` bytes) | `MIT` | Bundled Rust crates: `pyo3 0.30.1`, `libc 0.2.191`, `once_cell 1.21.4` |
| `NOTICE.md` (`1737` bytes) | Attribution | Upstream commit `c2e03f26442ab2e4b9e14c3919a85eede2f86d84`; notes PyAV carries FFmpeg separately |

---

## 3. Transitive Dependencies

| Dependency | Spec | Installed | License | Size / Notes |
|---|---|---|---|---|
| `platformdirs` | `>=4,<5` | `4.13.5` (`/usr/lib/python3.15/site-packages`) | (already a direct SaySo dep) | Satisfied via `--system-site-packages` |
| `av` (PyAV) | `>=19.0.2,<20` | `19.1.0` (`venv/lib64/python3.15/site-packages`) | `BSD-3-Clause` (bindings); bundles FFmpeg libs | **29,627,860 bytes wheel** / **111,946,281 bytes installed** (122 files; `bin/pyav` entry point) |

### PyAV (`av==19.1.0`) PyPI `cp312-abi3` Wheels
- `av-19.1.0-cp312-abi3-manylinux_2_28_x86_64.whl`: `29627860` bytes, SHA-256 `11b038fd6a842030fb7d2bc9bb43c1fe3fe57009f98fe7c9ac9a5c26e1c4c190`
- `av-19.1.0-cp312-abi3-win_amd64.whl`: `30079904` bytes, SHA-256 `08f65c244f6101d295d0562d7fccec842322c6835559054408d5a07a47b85bd7`
- `av-19.1.0-cp312-abi3-macosx_14_0_arm64.whl`: `20143144` bytes, SHA-256 `13cc54108dbbc010a15d94692319dd4184ec21cba46616f0517bf589dbdf8143`

`av.libs/` bundles 35 shared objects including `libavcodec`, `libavformat`, `libavfilter`, `libavdevice`, `libavutil`, `libswresample`, `libswscale`, `libSvtAv1Enc`, `libdav1d`, `libopus`, `libvpx`, `libvmaf`, `libwebp`, `libgnutls`, `libx264-3d1f6fe9.so.165`, and `libx265-8033038c.so.217` (plus auditwheel-bundled `libXau`, `libdrm`, `libxcb*`). SaySo does not redistribute `av` inside its wheel; if SaySo is ever frozen/bundled downstream, PyAV's bundled FFmpeg/`libx264`/`libx265` licensing must be reviewed.

---

## 4. Upstream Model Cross-Check (`dkaraush/tinyasr@c2e03f26442ab2e4b9e14c3919a85eede2f86d84`)

Verified independently via both the GitHub Git Trees API (`truncated: False`) and streamed HTTPS downloads from `raw.githubusercontent.com`:

| Asset | Upstream Path | Format | Git Blob SHA-1 | Compressed Bytes | Compressed SHA-256 | Matches `models.json` | Decompressed Bytes | Decompressed SHA-256 |
|---|---|---|---|---:|---|---|---:|---|
| `en-ru-uk` | `models/en-ru-uk.tzf.gz` | `TZF3` | `b3c9fc7d8f0270eaeae847dfb85d43e81450308f` | `33400935` | `5215d4e6c90b9c119f1267862d83833ba5b6ea9c28c5df4ebefe4265e26f2f53` | **Yes (exact)** | `38257705` | `78ab8bfdf294829dcc804ec9403283bb9ce4e69483ea59812c49ea5934b7ee69` |
| `silero_vad` | `models/silero_vad.onnx.gz` | `ONNX` (v6.3) | `a7c248644718ed29544de783889463a292995045` | `1936861` | `4f4fd094f7d05a852d037c5c190c91fd2c0b87047f4f788da63ad7322e7fbc13` | **Yes (exact)** | `2204103` | `f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31` |
| `tinylid` (**excluded**) | `models/tinylid.bin.gz` | `TLID` | `80dfd7679551ab9c2e8e4319e77810aeadea3dd8` | `3878012` | (not downloaded; never allowlisted) | N/A | N/A | N/A |

- **Combined Sprint 9 download:** `35,337,796` bytes compressed (`~33.70 MiB`); `40,461,808` bytes decompressed (`~38.59 MiB`).
- **Silero VAD cross-check:** Decompressed SHA-256 `f6f4407b41e05e277e7f5cfd9b9ae957b1dfe763c6076a934734c0b448e09b31` matches `NOTICE.md`'s reference to `snakers4/silero-vad@63d4a2a7bfce8cd9bb39ed8fa0afcb5236d73e01`.
- **Final URLs (no redirect observed):** Both `raw.githubusercontent.com` URLs served directly with matching final URL.
- **SaySo cache path (Linux):** `platformdirs.user_cache_dir("sayso", appauthor=False) / "tinyasr"` → `/var/home/drusifer/.cache/sayso/tinyasr`. (TinyASR's own unused internal path would be `/var/home/drusifer/.cache/tinyasr`.)

---

## 5. Verified `tinyasr==0.3.0` API & `offline=True` Behavior (for Neo)

### Signatures & Types
- `Model.__init__(self, model: str | Path, *, vad: str | Path | None = None, offline: bool = False, threads: int = 1) -> None`
- `Model.stream(self, *, language: str | Sequence[str] | None = None) -> Stream`
- `Stream.push(self, pcm: bytes) -> tuple[Partial | Commit | Language, ...]` — accepts up to 1 s of raw 16 kHz mono signed 16-bit LE PCM (`TypeError` if not `bytes`).
- `Stream.finish(self) -> tuple[Partial | Commit | Language, ...]` — flushes final events and closes; subsequent calls return `()`.
- `Stream.close(self) -> None` — cancels without flushing.
- `Word(text: str, start: float, end: float, join: bool)` (frozen, slotted dataclass).
- `Partial(open: tuple[Word, ...], tail: tuple[Word, ...])` — replaces uncommitted draft.
- `Commit(words: tuple[Word, ...])` — appends final words and clears previous draft.
- `Language(code: str)` — sent only when detector chooses among multiple base languages; **not sent** when single `language="en"` is passed (so `_detector` / `tinylid` is never accessed!).
- `Result.text` word-joining rule: `''.join((' ' if i and not word.join else '') + word.text for i, word in enumerate(words))`.
- `StreamLimitError`: subclass of `ValueError` (`StreamLimitError -> ValueError -> Exception -> BaseException -> object`).
- `tinyasr._native._STREAM_MAX_BYTES = 9600000` (`300.0` seconds at 16 kHz mono PCM16).

### `offline=True` & Format Findings
1. **Verified local invocation:** Always pass **explicit `Path` objects for both `model` and `vad` plus `offline=True`**:
   `tinyasr.Model(asr_path, vad=vad_path, offline=True)`.
   - Tested with nonexistent `model="en-ru-uk", offline=True`: raises `FileNotFoundError` pointing at `tinyasr`'s internal `~/.cache/tinyasr/<sha256>.gz`.
   - Tested with nonexistent explicit `Path` (and `str`) + `vad=Path(...)` + `offline=True`: `_models.load()` bypasses `_cached()` completely and raises `FileNotFoundError` on the supplied path, with zero network calls and zero access to `~/.cache/tinyasr`.
2. **`.gz` vs decompressed format:** `_models._read(path)` checks magic `b'\x1f\x8b'`. If gzipped, it decompresses in memory using `gzip.GzipFile(fileobj=f).read()`; otherwise it reads raw bytes. Storing verified `.gz` files on disk works directly and saves ~4.9 MiB.
3. **Important `SEC-021` / gzip-bomb note:** `tinyasr._models._read()` does **not** cap decompressed output size. `sayso/local_models.py` must verify exact compressed byte size + SHA-256 **and** verify decompression against a hard output-byte cap (`38257705` / `2204103`, or tight cap e.g. exact expected bytes) before atomic `os.replace`, and re-verify SHA-256 before passing paths to `Model(...)`.

---

## 6. Build & Package Verification

### `bobp make setup` (log: `build/build.out`, exit 0)
- Installed `tinyasr-0.3.0-cp312-abi3-manylinux_2_28_x86_64.whl` (`816968` bytes) and `av-19.1.0-cp312-abi3-manylinux_2_28_x86_64.whl` (`29627860` bytes) into `venv/`.
- Zero compilation; no `cargo`, `rustc`, or `ffmpeg` present.
- Existing quirk observed: `Found existing installation: sayso 0.9.0 ... Not uninstalling sayso at /var/home/drusifer/Projects/sayso, outside environment ... Successfully installed av-19.1.0 sayso-0.8.0 tinyasr-0.3.0`. Both `sayso-0.8.0.dist-info` and `sayso-0.9.0.dist-info` exist in `venv/lib/python3.15/site-packages/`. `import sayso` resolves to repo `0.9.0`. Pre-existing `sayso.ui.qml` setuptools warning remains nonfatal.

### `bobp make package` (log: `build/build.out`, exit 0)
- Artifact: `build/package/sayso-0.9.0-py3-none-any.whl`
- Size: `835597` bytes; entries: `119`
- SHA-256: `1abb24ad4cc9af609fc094ba6193edc5df21207e08d6cbb8cd673492abfae1eb`
- `METADATA`: `Name: sayso`, `Version: 0.9.0`, `License-Expression: GPL-3.0-only`, `Requires-Python: >=3.12`, `Requires-Dist: tinyasr<0.4,>=0.3`
- Model/binary entries (`.gz`, `.tzf`, `.onnx`, `.bin`, `.so`, `.dll`, `.dylib`, `.pt`, `.safetensors`): **`[]` (none)**
- `data/` and `qml/` entries: only the 11 tracked files in `sayso/data/` (`Arimo*.ttf`, `Arimo-*.txt`, SVGs, `.desktop`) and `DiffView.qml`, `Main.qml`, `Settings.qml`. (The size jump from `0.8.0`'s ~138 KB is the pre-existing tracked `Arimo-Italic.ttf` `543196` bytes + `Arimo.ttf` `496268` bytes.)

---

## 7. Security-Tooling Gap Triage (Out of Scope — `SEC-007`)

Confirmed read-only (no edits made to `.githooks/pre-commit` or `Makefile` per Phase 0 constraints):

| Gap | Current State | Triage |
|---|---|---|
| `.githooks/pre-commit` | Executable (`-rwxr-xr-x`), `core.hooksPath = .githooks`, `gitleaks 8.30.1`. Calls legacy `gitleaks protect --staged --redact` (missing `--ignore-gitleaks-allow`). | Pre-existing; **out of Sprint 9 scope** unless owner authorizes hook update (`gitleaks git --pre-commit --staged --redact --ignore-gitleaks-allow`). |
| `Makefile` `security-scan-secrets` | Runs `gitleaks detect --source .` (committed history only; misses uncommitted working tree and `--ignore-gitleaks-allow`). | Pre-existing; **out of Sprint 9 scope** unless owner authorizes Makefile security-target change. |
| `security-scan-sast` target | Absent; `bandit -q -r sayso` runs only inside `make lint` without `--ignore-nosec` reporting. | Pre-existing; **out of Sprint 9 scope** unless owner authorizes. |
| Lockfile / `pip-audit` (`SEC-007`) | `pip-audit` absent on host; no lockfile or wheel hash pinning (e.g. `tinyasr>=0.3,<0.4` rather than `==0.3.0` + hash). | Carried under `SEC-007` (noted alongside `SEC-020`). Note for owner/Switch: exact pin `tinyasr==0.3.0` vs `>=0.3,<0.4` remains a policy choice; Phase 0 followed `ADR-0026` (`>=0.3,<0.4`). |

---

## 8. Not Performed

- No tests or lint runs (not authorized/needed for manifest+SDLC Phase 0).
- No clean `distclean` rebuild (preserving existing `venv/` and avoiding wiping `sayso-0.8.0`/`0.9.0` without request; deferred to sprint-close `*devops sdlc-check` or owner instruction).
- No Windows `win_amd64` / Python 3.14 install or runtime test.
- No commits, pushes, desktop `install`, or release actions.
