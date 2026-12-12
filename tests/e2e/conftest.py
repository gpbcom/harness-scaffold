from __future__ import annotations

import sys

# The pseudo-terminal tests of init/ import fcntl and termios, which Windows lacks: they are not even collected there.
collect_ignore_glob = ["init/*"] if sys.platform == "win32" else []
