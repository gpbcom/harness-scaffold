from __future__ import annotations

# Standard library imports
import json
import os
import shutil
import sys
from pathlib import Path
from typing import ClassVar, Dict, List

# Third-party imports
from pydantic import JsonValue


class RecordingGit:
    """A stand-in git executable that records each call, then runs the real Git."""

    SCRIPT: ClassVar[str] = """#!{python}
import json
import os
import subprocess
import sys

entry = {{"arguments": sys.argv[1:]}}
for name in ("LC_ALL", "LANGUAGE", "GIT_TERMINAL_PROMPT"):
    entry[name] = os.environ.get(name)
with open({calls!r}, "a", encoding="utf-8") as stream:
    stream.write(json.dumps(entry) + "\\n")
sys.exit(subprocess.run([{git!r}, *sys.argv[1:]], check=False).returncode)
"""

    def __init__(self, folder: Path) -> None:
        self.folder = folder

    def install(self) -> Path:
        self.folder.mkdir(parents=True, exist_ok=True)
        script = self.folder / "git"
        search = os.pathsep.join(
            entry for entry in os.environ.get("PATH", os.defpath).split(os.pathsep) if Path(entry) != self.folder
        )
        real = shutil.which("git", path=search)
        assert real is not None, "Git is not installed"
        text = self.SCRIPT.format(python=sys.executable, calls=str(self.folder / "calls.jsonl"), git=real)
        script.write_text(text, encoding="utf-8")
        script.chmod(0o755)
        return script

    def calls(self) -> List[Dict[str, JsonValue]]:
        record = self.folder / "calls.jsonl"
        if not record.is_file():
            return []
        return [json.loads(line) for line in record.read_text(encoding="utf-8").splitlines()]
