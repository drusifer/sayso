"""Status cue names and candidate sound files, independent of playback."""

from pathlib import Path

READY, CLOSED, CLEANUP, FAILED = "ready", "closed", "cleanup", "failed"
CUE_FILES = {
    READY: "network-connectivity-established.oga",
    CLOSED: "network-connectivity-lost.oga",
    CLEANUP: "audio-volume-change.oga",
    FAILED: "window-attention.oga",
}


def system_sounds() -> dict[str, str]:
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
