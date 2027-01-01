"""Path selection reads only; runtime security checks use private temporary dirs."""

# ruff: noqa: S101
import os
import sys
from pathlib import Path

import pytest

from sayso.system.paths import cache_dir, config_dir, config_file, runtime_dir


@pytest.mark.skipif(os.name != "nt", reason="Windows profile paths")
def test_windows_profile_paths_are_isolated_and_read_lookup_creates_nothing(
    monkeypatch, tmp_path
):
    monkeypatch.setattr(
        "platformdirs.windows.get_win_folder", lambda _name: str(tmp_path)
    )
    assert config_dir() == tmp_path / "sayso"
    assert not config_dir().exists()
    (tmp_path / "Temp").mkdir()
    expected = tmp_path / "Temp" / "sayso"
    assert runtime_dir() == expected
    assert not expected.exists()
    assert runtime_dir(create=True) == expected
    assert expected.is_dir()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux XDG namespace")
def test_config_uses_existing_linux_namespace_without_creating_it(
    monkeypatch, tmp_path
):
    root = tmp_path / "settings"
    monkeypatch.setenv("XDG_CONFIG_HOME", str(root))
    assert config_dir() == root / "sayso"
    assert config_file("stt.env") == str(root / "sayso" / "stt.env")
    assert not root.exists()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux home config")
def test_config_without_xdg_keeps_home_dot_config(monkeypatch, tmp_path):
    monkeypatch.delenv("XDG_CONFIG_HOME", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("HOME", str(tmp_path))
    assert config_dir() == tmp_path / ".config" / "sayso"


@pytest.mark.parametrize("name", ["", ".", "..", "../other", "sub/file"])
def test_config_filename_rejects_empty_and_traversal_names(name):
    with pytest.raises(ValueError, match="basename"):
        config_file(name)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux XDG runtime")
def test_missing_or_relative_runtime_rejected_without_tmp_fallback(monkeypatch):
    monkeypatch.delenv("XDG_RUNTIME_DIR", raising=False)
    with pytest.raises(ValueError, match="runtime"):
        runtime_dir()
    monkeypatch.setenv("XDG_RUNTIME_DIR", "relative")
    with pytest.raises(ValueError, match="runtime"):
        runtime_dir()


@pytest.mark.skipif(
    not sys.platform.startswith("linux"), reason="Linux runtime mode bits"
)
def test_runtime_is_private_and_read_lookup_does_not_create(monkeypatch, tmp_path):
    root = tmp_path / "runtime"
    root.mkdir(mode=0o700)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(root))
    assert runtime_dir() == root / "sayso"
    assert not (root / "sayso").exists()
    assert runtime_dir(create=True).stat().st_mode & 0o777 == 0o700


@pytest.mark.skipif(
    not sys.platform.startswith("linux"), reason="Linux XDG runtime base"
)
def test_runtime_rejects_symlinks_and_accessible_base(monkeypatch, tmp_path):
    root = tmp_path / "runtime"
    root.mkdir(mode=0o755)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(root))
    with pytest.raises(ValueError, match="runtime"):
        runtime_dir(create=True)
    root.chmod(0o700)
    alias = tmp_path / "alias"
    alias.symlink_to(root, target_is_directory=True)
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(alias))
    with pytest.raises(ValueError, match="runtime"):
        runtime_dir(create=True)
    assert not (root / "sayso").exists()


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux uid ownership")
def test_runtime_rejects_wrong_owner(monkeypatch, tmp_path):
    monkeypatch.setenv("XDG_RUNTIME_DIR", str(tmp_path))
    monkeypatch.setattr(os, "getuid", lambda: tmp_path.stat().st_uid + 1)
    with pytest.raises(ValueError, match="runtime"):
        runtime_dir(create=True)


@pytest.mark.parametrize("name", ["", ".", "..", "../other", "sub/file", r"sub\file"])
def test_cache_dir_rejects_empty_and_traversal_names(name):
    with pytest.raises(ValueError, match="basename"):
        cache_dir(name)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux XDG cache")
def test_cache_dir_is_private_and_lookup_does_not_create(monkeypatch, tmp_path):
    root = tmp_path / "cache"
    monkeypatch.setenv("XDG_CACHE_HOME", str(root))
    expected = root.resolve() / "sayso" / "tinyasr"
    assert cache_dir("tinyasr") == expected
    assert not (root / "sayso").exists()
    created = cache_dir("tinyasr", create=True)
    assert created == expected
    assert created.is_dir()
    assert (created.parent.stat().st_mode & 0o777) == 0o700
    assert (created.stat().st_mode & 0o777) == 0o700


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux symlink HOME")
def test_cache_dir_allows_symlinked_home_prefix_without_weakening_leaves(
    monkeypatch, tmp_path
):
    real_home = tmp_path / "var" / "home"
    real_cache = real_home / "user" / ".cache"
    real_cache.mkdir(parents=True, mode=0o755)
    link_home = tmp_path / "home"
    link_home.symlink_to(real_home, target_is_directory=True)
    monkeypatch.setenv("XDG_CACHE_HOME", str(link_home / "user" / ".cache"))

    created = cache_dir("tinyasr", create=True)
    assert created == real_cache / "sayso" / "tinyasr"
    assert (created.parent.stat().st_mode & 0o777) == 0o700
    assert (created.stat().st_mode & 0o777) == 0o700

    # A symlinked leaf under the symlinked HOME prefix is still rejected.
    target = tmp_path / "outside"
    target.mkdir(mode=0o700)
    other = real_cache / "sayso" / "other"
    other.symlink_to(target, target_is_directory=True)
    with pytest.raises(ValueError, match="cache"):
        cache_dir("other", create=True)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux cache base")
def test_cache_dir_rejects_symlink_base_and_bad_leaf_mode_without_chmod(
    monkeypatch, tmp_path
):
    real_root = tmp_path / "real_cache"
    real_root.mkdir(mode=0o700)
    alias = tmp_path / "alias_cache"
    alias.symlink_to(real_root, target_is_directory=True)
    monkeypatch.setenv("XDG_CACHE_HOME", str(alias))
    with pytest.raises(ValueError, match="cache"):
        cache_dir("tinyasr", create=True)
    assert not (real_root / "sayso").exists()

    monkeypatch.setenv("XDG_CACHE_HOME", str(real_root))
    app_dir = real_root / "sayso"
    for unsafe_mode in (0o775, 0o777):
        if not app_dir.exists():
            app_dir.mkdir(mode=unsafe_mode)
        app_dir.chmod(unsafe_mode)
        with pytest.raises(ValueError, match="cache"):
            cache_dir("tinyasr", create=True)
        assert (app_dir.stat().st_mode & 0o777) == unsafe_mode  # never chmod'd

    # Qt creates ~/.cache/sayso at 0o755 for qmlcache/shader caches; accept it
    # without chmod while keeping the tinyasr leaf directory strictly 0o700.
    app_dir.chmod(0o755)
    leaf = cache_dir("tinyasr", create=True)
    assert leaf == app_dir / "tinyasr"
    assert (app_dir.stat().st_mode & 0o777) == 0o755  # never chmod'd
    assert (leaf.stat().st_mode & 0o777) == 0o700

    leaf.chmod(0o755)
    with pytest.raises(ValueError, match="cache"):
        cache_dir("tinyasr", create=True)
    assert (leaf.stat().st_mode & 0o777) == 0o755  # never chmod'd

    # Foreign owner or symlinked app_dir is still rejected even at 0o755.
    app_link = tmp_path / "cache_with_link"
    app_link.mkdir(mode=0o700)
    outside = tmp_path / "outside_app"
    outside.mkdir(mode=0o755)
    (app_link / "sayso").symlink_to(outside, target_is_directory=True)
    monkeypatch.setenv("XDG_CACHE_HOME", str(app_link))
    with pytest.raises(ValueError, match="cache"):
        cache_dir("tinyasr", create=True)


@pytest.mark.skipif(not sys.platform.startswith("linux"), reason="Linux uid ownership")
def test_cache_dir_rejects_foreign_leaf_without_chmod(monkeypatch, tmp_path):
    root = tmp_path / "cache"
    app_dir = root / "sayso"
    leaf = app_dir / "tinyasr"
    leaf.mkdir(parents=True, mode=0o700)
    app_dir.chmod(0o700)
    monkeypatch.setenv("XDG_CACHE_HOME", str(root))
    monkeypatch.setattr(os, "getuid", lambda: leaf.stat().st_uid + 1)
    with pytest.raises(ValueError, match="cache"):
        cache_dir("tinyasr", create=True)
    assert (leaf.stat().st_mode & 0o777) == 0o700
