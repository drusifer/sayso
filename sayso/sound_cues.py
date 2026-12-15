"""Status cue names and candidate sound files, independent of playback."""

import os
from pathlib import Path

from sayso.system.host import WINDOWS

READY, CLOSED, CLEANUP, FAILED = "ready", "closed", "cleanup", "failed"
CUE_FILES = {
    READY: "network-connectivity-established.oga",
    CLOSED: "network-connectivity-lost.oga",
    CLEANUP: "audio-volume-change.oga",
    FAILED: "window-attention.oga",
}


WINDOWS_FILES = {
    READY: "Speech On.wav",
    CLOSED: "Speech Off.wav",
    CLEANUP: "Windows Ding.wav",
    FAILED: "Windows Error.wav",
}


def system_sounds() -> dict[str, str]:
    if WINDOWS:
        media = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "Media"
        found = {cue: media / name for cue, name in WINDOWS_FILES.items()}
        return {cue: str(path) for cue, path in found.items() if path.is_file()}
    paths = {}
    for cue, name in CUE_FILES.items():
        for root in ("/usr/share/sounds", "/run/host/usr/share/sounds"):
            path = Path(root) / "freedesktop" / "stereo" / name
            try:
                if path.is_file():
                    paths[cue] = str(path)
                    break
            except OSError:
                continue
    return paths
