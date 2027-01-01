- [x] **REL-1.0.0:** Wrap up Sprint 9 (`FIX-S9-1`, `FIX-S9-2`, `REF-S9-1`, `REF-S9-2`) and execute the full **SaySo `1.0.0`** release on `main` (per `docs/SDLC.md` and owner authorization).
  (*Owner: Trin | Level: L3 | Trace: owner release request (2027-01-01); Sprint 9 (`STORY-SAYSO-35..39`); `FIX-S9-1`/`2`; `REF-S9-1`/`2` | Verification: Neo version/doc/sanity checks → Tank `bobp make clean`, `bobp make package`, full `bobp make test-q`, `bobp make lint` (`10.00/10`, Bandit `0`), commit `release: SaySo 1.0.0`, `git push origin main`, `bobp make release`, read-only `gh release view v1.0.0` & `gh run list --workflow release.yml --limit 3` → Trin independent tag/HEAD/`origin`/wheel/Release/Actions verification.*)
  - **Neo scope (release prep):**
    - Confirm `requires-python = ">=3.12"` (Python 3.11 stays on `v0.9.0`; keep those exact statements untouched in `docs/SDLC.md`, `docs/DECISIONS.md`, and `docs/USER_GUIDE.md`).
    - Bump `version = "1.0.0"` in `pyproject.toml` (update `description`, add `"tinyasr"` and `"offline"` to `keywords`, change classifier to `"Development Status :: 5 - Production/Stable"`) and `__version__ = "1.0.0"` in `sayso/__init__.py` (update docstring).
    - Remove stale `sayso.audio_level` mention in `sayso/speech_stream.py:3` docstring.
    - Add `docs/releases/1.0.0.md` dated `2027-01-01` (matching `0.9.0.md` style, with `## Upgrading from 0.9.0`).
    - Update `README.md` (Local TinyASR + optional Remote Kyutai, step 3 optional server, Upgrading to `1.0.0`, prepend `[v1.0.0]` release notes link).
    - Update `docs/USER_GUIDE.md` (live IBus preedit draft delivery for Cleanup ON/OFF, active engine indicator, owner live Linux acceptance, Windows still pending; keep `"Python 3.11 users stay on v0.9.0"`).
    - Update `docs/DECISIONS.md` (`ADR-0026` confirmed for `v1.0.0`; `ADR-0027`/`ADR-0029` owner live Linux accepted, Windows pending).
  - **Tank scope (package, commit, push, release):**
    - `bobp make clean`, `bobp make package` (verify `sayso-1.0.0-py3-none-any.whl` metadata, SHA-256, zero weights/binaries/`spikes/`).
    - Full `bobp make test-q` and `bobp make lint` (`10.00/10`, Bandit `0`).
    - Update `docs/SDLC.md` `Last verified:`; preserve `stash@{0}`.
    - Single commit `release: SaySo 1.0.0` (incl. staged `.agents/` & `agents/templates/`, NO `--no-verify`), `git push origin main`, `bobp make release`.
    - Read-only `gh release view v1.0.0` and `gh run list --workflow release.yml --limit 3` (do NOT alter/bypass `pypi` approval; do NOT run `make install` or `make run`).
  - **Trin scope (post-release verification):**
    - Independently verify commit/tag/`origin/main` SHAs match, clean `sayso` & `pyproject.toml`, `stash@{0}` preserved, wheel metadata & SHA-256, GitHub Release `v1.0.0`, and Actions `release.yml` status.
  - **Gates:** Neo (release prep done: `62 passed`, lint `10.00/10`, Bandit `0`) → Tank (released: commit `c86181ce0ac0c0144f0a6a0cf816f0ec02bc7631`, tag `v1.0.0`, wheel SHA-256 `4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f`, `1231 passed, 5 skipped`, `91%` cov, `10.00/10`, `gitleaks` 425 commits/0 leaks, release `https://github.com/drusifer/sayso/releases/tag/v1.0.0`, Actions run `53094939223`) → Trin (active post-release verification).

```bobp-handoff
{"version": 2, "loop": "REL-1.0.0", "kind": "deploy", "step": "3 - post-release verification",
 "output": "Tank released SaySo v1.0.0 (commit c86181ce0ac0c0144f0a6a0cf816f0ec02bc7631, wheel SHA-256 4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f, 1231p/5s 91% cov, lint 10.00/10, gitleaks 425c/0 leaks, run 53094939223). Trin verifies tag/HEAD/origin/stash/wheel/Release/Actions",
 "next": null}
```

## Result
Neo prep (`62 passed`, lint `10.00/10`, Bandit `0`; `1.0.0` bump, `docs/releases/1.0.0.md`, `README.md`, `USER_GUIDE.md`, `DECISIONS.md`).
Tank release: `c86181ce0ac0c0144f0a6a0cf816f0ec02bc7631`, tag `v1.0.0`, wheel `856362` B / `123` entries / SHA-256 `4fc747e2798c2872c512bacf46bd5277ff9e6a14d7a1cefac253b12f7a0fa12f`.
`1231 passed, 5 skipped`, `91%` cov, lint `10.00/10`, `gitleaks` 425 commits / 0 leaks; GH Release `v1.0.0`; Actions `53094939223`.
Trin post-release QA PASS: refs match, `stash@{0}` intact, wheel verified, `build` succeeded in 16s, `publish` waiting on owner `pypi` approval.
