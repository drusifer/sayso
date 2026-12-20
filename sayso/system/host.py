"""Which desktop this is. Code outside `system` asks here, never `sys.platform`."""

import sys

WINDOWS = sys.platform == "win32"
__all__ = ["WINDOWS", "desktop"]

if WINDOWS:
    from sayso.win import host as desktop
else:
    from sayso.linux import host as desktop
