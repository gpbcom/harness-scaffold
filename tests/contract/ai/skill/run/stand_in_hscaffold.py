from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Dict

# Third-party imports
from pydantic import JsonValue


class StandInHscaffold:
    """A stand-in ``hscaffold`` executable that records its call, prints a line and exits with a given code.

    Attributes:
        OUTPUT (ClassVar[str]): The line the stand-in prints.
        folder (Path): The folder the executable is written in.
        record_path (Path): The JSON file the call is recorded in.
    """

    OUTPUT: ClassVar[str] = "The stand-in hscaffold ran."

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.record_path = folder / "record.json"

    def _script(self, exit_code: int) -> str:
        lines = [
            "import json",
            "import os",
            "import sys",
            f"with open({str(self.record_path)!r}, 'w', encoding='utf-8') as record:",
            "    json.dump({'arguments': sys.argv[1:], 'folder': os.getcwd()}, record)",
            f"print({self.OUTPUT!r})",
            f"sys.exit({exit_code})",
        ]
        return "\n".join(lines) + "\n"

    def install(self, exit_code: int) -> None:
        self.folder.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            script = self.folder / "stand_in.py"
            script.write_text(self._script(exit_code), encoding="utf-8")
            launcher = self.folder / "hscaffold.cmd"
            launcher.write_text(f'@echo off\n"{sys.executable}" "{script}" %*\n', encoding="utf-8", newline="\r\n")
        else:
            launcher = self.folder / "hscaffold"
            launcher.write_text(f"#!{sys.executable}\n{self._script(exit_code)}", encoding="utf-8")
            launcher.chmod(0o755)

    def record(self) -> Dict[str, JsonValue]:
        data: Dict[str, JsonValue] = json.loads(self.record_path.read_text(encoding="utf-8"))
        return data
