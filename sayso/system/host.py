"""Which desktop this is. Code outside `system` asks here, never `sys.platform`."""

import sys

WINDOWS = sys.platform == "win32"
