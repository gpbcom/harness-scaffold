from __future__ import annotations

# Standard library imports
import json
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
from pydantic import JsonValue


class StandInTool:
    """An executable ``claude`` that answers each headless run from a plan file and records every one.

    The plan file is named by the environment variable ``PLAN_VARIABLE``. Each answer holds the standard output to
    print and, optionally, a file to write below the working folder first and seconds to wait before answering. The
    last answer serves every later run.
    Asking the version is no run, so it is neither recorded nor answered from the plan.
    """

    EXECUTABLE: ClassVar[str] = "claude"
    PLAN_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_PLAN"
    PLAN_FILE: ClassVar[str] = "plan.json"
    LOG_FILE: ClassVar[str] = "calls.jsonl"
    SCRIPT: ClassVar[str] = """
import json
import os
import sys
import time
from pathlib import Path

arguments = sys.argv[1:]
if "--version" in arguments:
    print("1.0.0 (Claude Code)")
    sys.exit(0)
sys.stdin.read()
plan = Path(os.environ["HSCAFFOLD_STAND_IN_PLAN"])
log = plan.with_name("calls.jsonl")
with log.open("a", encoding="utf-8") as handle:
    handle.write(json.dumps(arguments) + "\\n")
starts = len(log.read_text(encoding="utf-8").splitlines())
answers = json.loads(plan.read_text(encoding="utf-8"))
answer = answers[min(starts, len(answers)) - 1]
if answer["write"] is not None:
    written = Path.cwd() / answer["write"]
    written.parent.mkdir(parents=True, exist_ok=True)
    written.write_text("WRITTEN_BY_THE_AGENT = True\\n", encoding="utf-8")
time.sleep(answer["wait-s"])
sys.stdout.write(answer["stdout"])
"""

    def __init__(self, folder: Path) -> None:
        self.folder = folder
        folder.mkdir(parents=True, exist_ok=True)
        self.plan_file = folder / self.PLAN_FILE
        self.executable = folder / self.EXECUTABLE
        self.executable.write_text(f"#!{sys.executable}\n{self.SCRIPT}", encoding="utf-8")
        self.executable.chmod(0o755)

    ############################
    # Publicly Exposed Methods #
    ############################

    def raw(self, stdout: str, write: Optional[str] = None, wait_s: int = 0) -> Dict[str, JsonValue]:
        return {"stdout": stdout, "write": write, "wait-s": wait_s}

    def text(self, text: str, write: Optional[str] = None) -> Dict[str, JsonValue]:
        envelope = {"type": "result", "is_error": False, "result": text}
        return self.raw(json.dumps(envelope), write)

    def answer(self, result: Dict[str, JsonValue], write: Optional[str] = None) -> Dict[str, JsonValue]:
        return self.text(json.dumps(result), write)

    def plan(self, *answers: Dict[str, JsonValue]) -> None:
        self.plan_file.write_text(json.dumps(list(answers)), encoding="utf-8")

    def calls(self) -> List[List[str]]:
        log = self.folder / self.LOG_FILE
        if not log.is_file():
            return []
        return [json.loads(line) for line in log.read_text(encoding="utf-8").splitlines()]
