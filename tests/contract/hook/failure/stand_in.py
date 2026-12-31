from __future__ import annotations

# Standard library imports
import subprocess
from typing import Dict, List, Optional, Tuple

# Third-party imports
from pydantic import JsonValue


class GuardStandIn:
    def __init__(self, fail_closed: Optional[Tuple[str, JsonValue]]) -> None:
        self.fail_closed = fail_closed

    def goes_on(self, entry: Dict[str, JsonValue], arguments: List[str], timeout_s: float) -> bool:
        try:
            code = subprocess.run(
                arguments, timeout=timeout_s, check=False, capture_output=True, stdin=subprocess.DEVNULL
            ).returncode
        except (FileNotFoundError, subprocess.TimeoutExpired):
            code = None
        if code in (0, 2):
            return code == 0
        return self.fail_closed is None or entry.get(self.fail_closed[0]) != self.fail_closed[1]
