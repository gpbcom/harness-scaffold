from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar


class StandInEngine:
    """The engine that answers like ``hscaffold``, so CI replays a ticket without a paid call (D42).

    Attributes:
        NAME (ClassVar[str]): The file name of the executable.
        VERSION (ClassVar[str]): The version the stand-in prints.
        SOURCE (ClassVar[str]): The Python source of the stand-in, which reads ``VERSION``, ``ROUNDS`` and
            ``FINDINGS``.

    Notes:
        - The written file defines ``VERSION``, ``ROUNDS`` and ``FINDINGS`` above ``SOURCE``.
        - ``ticket run <id>`` calls ``claude`` from the PATH once, then writes the review record of the ticket under
          the working folder.
    """

    NAME: ClassVar[str] = "hscaffold"
    VERSION: ClassVar[str] = "0.0.0+stand-in"
    SOURCE: ClassVar[str] = """
import json
import subprocess
import sys
from pathlib import Path

arguments = sys.argv[1:]
if arguments == ["--version"]:
    print(VERSION)
    sys.exit(0)
if arguments[:1] == ["init"]:
    sys.exit(0)
if len(arguments) != 3 or arguments[:2] != ["ticket", "run"]:
    sys.exit(2)

answer = subprocess.run(
    ["claude", "-p", "stand-in", "--output-format", "json"],
    stdin=subprocess.DEVNULL,
    capture_output=True,
    check=True,
)
sys.stdout.buffer.write(answer.stdout)
record = {
    "ticket": arguments[2],
    "mode": "full",
    "rounds": ROUNDS,
    "blocking": [],
    "follow-ups": [
        {"severity": "follow-up", "text": f"Stand-in finding {number}."} for number in range(1, FINDINGS + 1)
    ],
}
folder = Path("docs") / "tickets" / arguments[2] / "tests-evidences"
folder.mkdir(parents=True, exist_ok=True)
(folder / "review-findings.json").write_text(json.dumps(record), encoding="utf-8")
"""

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, folder: Path, rounds: int, findings: int) -> Path:
        """Write the executable stand-in.

        Args:
            folder (Path): The folder that receives the executable.
            rounds (int): The fix rounds its review record holds.
            findings (int): The follow-up findings its review record holds.

        Returns:
            Path: The executable.
        """
        script = folder / self.NAME
        head = f"#!{sys.executable}\nVERSION = {self.VERSION!r}\nROUNDS = {rounds!r}\nFINDINGS = {findings!r}\n"
        script.write_text(f"{head}{self.SOURCE}", encoding="utf-8")
        script.chmod(0o755)
        return script
