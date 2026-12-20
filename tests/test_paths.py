"""Path selection reads only; runtime security checks use private temporary dirs."""

# ruff: noqa: S101
import os
import sys
from pathlib import Path

import pytest

from sayso.system.paths import config_dir, config_file, runtime_dir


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
