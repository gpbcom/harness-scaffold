from __future__ import annotations

import json
import stat
import sys
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue


class StandInInstaller:
    """Stand-in ``uv`` and ``pipx`` programs in one folder, which record each call in a file.

    Each record holds the program's name, its arguments, and whether the file named last existed, with its SHA-256.
    """

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        self.folder.mkdir(parents=True, exist_ok=True)
        self.record = folder.parent / "installer-calls.jsonl"

    def add(self, name: str, code: int = 0, output: str = "", errors: str = "") -> Path:
        """Write a program that writes the given output and errors, then exits with the code."""
        return self._write(
            name,
            f"#!{sys.executable}\n"
            "import hashlib, json, pathlib, sys\n"
            "wheel = pathlib.Path(sys.argv[-1])\n"
            "found = wheel.is_file()\n"
            "digest = hashlib.sha256(wheel.read_bytes()).hexdigest() if found else ''\n"
            f"call = {{'program': {name!r}, 'argv': sys.argv[1:], 'found': found, 'digest': digest}}\n"
            f"with open({str(self.record)!r}, 'a', encoding='utf-8') as record:\n"
            "    record.write(json.dumps(call) + '\\n')\n"
            f"sys.stdout.buffer.write({output.encode('utf-8')!r})\n"
            f"sys.stderr.buffer.write({errors.encode('utf-8')!r})\n"
            f"sys.exit({code})\n",
        )

    def add_broken(self, name: str) -> Path:
        """Write a program that is found on the path but cannot be started, as its interpreter does not exist."""
        return self._write(name, f"#!{self.folder / 'no-interpreter'}\n")

    def calls(self) -> List[Dict[str, JsonValue]]:
        """Return the recorded calls, oldest first."""
        if not self.record.is_file():
            return []
        return [json.loads(line) for line in self.record.read_text(encoding="utf-8").splitlines()]

    def _write(self, name: str, text: str) -> Path:
        program = self.folder / name
        program.write_text(text, encoding="utf-8")
        program.chmod(program.stat().st_mode | stat.S_IXUSR)
        return program
