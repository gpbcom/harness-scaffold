from __future__ import annotations

# Standard library imports
import sys
from pathlib import Path
from typing import ClassVar


class AgentWrapper:
    """The executable that stands on the PATH as ``claude`` and logs the usage of every call.

    Attributes:
        NAME (ClassVar[str]): The file name of the executable.
        SOURCE (ClassVar[str]): The Python source of the wrapper, which reads ``TARGET`` and ``LOG``.

    Notes:
        - The written file defines ``TARGET`` and ``LOG`` above ``SOURCE``.
        - Both outputs are forwarded line by line, so a call that is stopped keeps what it had printed.
    """

    NAME: ClassVar[str] = "claude"
    SOURCE: ClassVar[str] = """
import json
import subprocess
import sys
import threading


def forward(source, sink):
    for line in iter(source.readline, b""):
        sink.write(line)
        sink.flush()


def record(line):
    try:
        answer = json.loads(line)
    except ValueError:
        return
    if not isinstance(answer, dict) or not isinstance(answer.get("usage"), dict):
        return
    entry = {
        "input_tokens": int(answer["usage"].get("input_tokens") or 0),
        "output_tokens": int(answer["usage"].get("output_tokens") or 0),
        "cost_usd": float(answer.get("total_cost_usd") or 0.0),
    }
    with open(LOG, "a", encoding="utf-8") as log:
        log.write(json.dumps(entry) + "\\n")


process = subprocess.Popen([TARGET, *sys.argv[1:]], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
errors = threading.Thread(target=forward, args=(process.stderr, sys.stderr.buffer))
errors.start()
for line in iter(process.stdout.readline, b""):
    sys.stdout.buffer.write(line)
    sys.stdout.buffer.flush()
    record(line)
errors.join()
code = process.wait()
sys.exit(code if code >= 0 else 128 - code)
"""

    ############################
    # Publicly Exposed Methods #
    ############################

    def write(self, folder: Path, target: Path, log: Path) -> Path:
        """Write the executable wrapper of one target.

        Args:
            folder (Path): The folder that receives the executable.
            target (Path): The real tool or the stand-in the wrapper runs.
            log (Path): The usage log the wrapper appends to.

        Returns:
            Path: The executable.

        Raises:
            ValueError: When ``folder`` is the target's own folder.
        """
        script = folder / self.NAME
        if folder.resolve() == target.absolute().parent.resolve() or script.resolve() == target.resolve():
            raise ValueError(f"The wrapper cannot be written in the folder of its target: {folder}.")
        head = f"#!{sys.executable}\nTARGET = {str(target.absolute())!r}\nLOG = {str(log.absolute())!r}\n"
        script.write_text(f"{head}{self.SOURCE}", encoding="utf-8")
        script.chmod(0o755)
        return script
