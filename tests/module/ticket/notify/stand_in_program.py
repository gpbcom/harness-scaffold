from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import yaml
from pydantic import JsonValue


class StandInProgram:
    """A real program for a command sink to run, which logs the notification it is given as its last argument."""

    SCRIPT: ClassVar[str] = """
import sys
from pathlib import Path

with Path(sys.argv[1]).open("a", encoding="utf-8") as log:
    log.write(sys.argv[-1] + "\\n")
"""
    EVENTS: ClassVar[List[str]] = [
        "checks-failed",
        "code-to-review",
        "comments-reported",
        "fix-plan-to-approve",
        "fix-pushed",
        "fix-to-review",
        "plan-to-approve",
        "run-capped",
        "run-deadlocked",
        "run-failed",
        "run-stopped",
        "tool-needs-input",
    ]

    def __init__(self, folder: Path) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        self.script = folder / "program.py"
        self.log = folder / "notifications.jsonl"
        self.script.write_text(self.SCRIPT, encoding="utf-8")

    ############################
    # Publicly Exposed Methods #
    ############################

    def configure(self, root: Path, command: Optional[List[str]] = None) -> None:
        """Add a command sink for every event to the ``harness.yaml`` of ``root``, running this program by default."""
        path = root / "harness.yaml"
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        sink: Dict[str, JsonValue] = {
            "kind": "command",
            "command": list(command) if command is not None else [sys.executable, str(self.script), str(self.log)],
            "events": list(self.EVENTS),
        }
        data.setdefault("orchestrator", {})["notify"] = {"sinks": [sink]}
        path.write_text(yaml.safe_dump(data, sort_keys=False), encoding="utf-8")

    def notifications(self) -> List[Dict[str, JsonValue]]:
        """Read what the program was given, one notification per run, empty when it never ran."""
        if not self.log.exists():
            return []
        return [json.loads(line) for line in self.log.read_text(encoding="utf-8").splitlines()]

    def events(self) -> List[JsonValue]:
        """Read the event of each notification, in order."""
        return [notification["event"] for notification in self.notifications()]
