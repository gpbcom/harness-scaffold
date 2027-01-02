from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Dict, List, Optional, Tuple

# First-party imports
from tests.harness.checks.recording_commands import RecordingCommands


class BuildingCommands(RecordingCommands):
    """A stand-in for the commands of the checks that writes a page where ``mkdocs build`` is told to build the site.

    ``build_code`` is the exit code of the build and ``code`` that of every other command; ``seen`` tells, for each
    command, whether the site folder held the built page when it ran.
    """

    def __init__(self, code: int = 0, out: str = "", build_code: int = 0) -> None:
        super().__init__(code, out)
        self.build_code = build_code
        self.site: Optional[Path] = None
        self.seen: List[bool] = []

    def run(self, command: List[str], cwd: Path, env: Optional[Dict[str, str]] = None) -> Tuple[int, str]:
        super().run(command, cwd, env)
        if "--site-dir" in command:
            self.site = Path(command[command.index("--site-dir") + 1])
            self.site.mkdir(parents=True, exist_ok=True)
            (self.site / "index.html").write_text("<html></html>", encoding="utf-8")
            self.seen.append(True)
            return self.build_code, self.out
        self.seen.append(self.site is not None and (self.site / "index.html").is_file())
        return self.code, self.out
