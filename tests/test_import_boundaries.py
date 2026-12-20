"""Final shipped-source boundaries, independent of installed GUI/native bindings."""

# ruff: noqa: S101
import ast
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "sayso"


def test_native_and_toolkit_imports_stay_in_their_owned_packages():
    failures = []
    for path in SOURCE.rglob("*.py"):
        relative = path.relative_to(SOURCE)
        area = relative.parts[0]
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            modules = []
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module or ""]
                assert not (
                    node.module == "gi.repository"
                    and any(alias.name in {"Gtk", "Gdk", "Adw"} for alias in node.names)
                ), relative
            for module in modules:
                allowed = (
                    (not module.startswith("gi") or area == "linux")
                    and (not module.startswith("PySide6") or area in {"ui", "system"})
                    and (not module.startswith("ctypes") or area == "win")
                    and not module.startswith("spikes")
                )
                if not allowed:
                    failures.append(f"{relative}:{node.lineno}: {module}")
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                platform_read = (node.value.id, node.attr) in {
                    ("sys", "platform"),
                    ("os", "name"),
                }
                if platform_read and area != "system" and relative.name != "runtime.py":
                    failures.append(f"{relative}:{node.lineno}: platform check")
    assert failures == []


def test_retired_modules_and_probe_have_no_shipped_compatibility_paths():
    for module in (
        "ibus_engine.py",
        "ibus_restore.py",
        "portal_shortcut.py",
        "former_name.py",
        "desktop_setup.py",
        "shortcut.py",
        "app.py",
        "window.py",
        "actions.py",
        "restart.py",
        "win/trial.py",
    ):
        assert not (SOURCE / module).exists(), module
    for item in ("trial.py", "test_trial.py", "README.md"):
        assert (ROOT / "spikes/windows_trial" / item).is_file()
