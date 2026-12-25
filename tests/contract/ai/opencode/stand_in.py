from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import ClassVar, List

# Third-party imports
from pydantic import JsonValue


class OpenCodeStandIn:
    """A stand-in for the OpenCode executable: it records its call and prints canned events.

    Attributes:
        RECORD_VARIABLE (ClassVar[str]): The variable that names the file the calls are appended to.
        MODE_VARIABLE (ClassVar[str]): The variable that names the answer to print.
        ANSWER (ClassVar[str]): The canned answer text.
        VERSION (ClassVar[str]): What ``--version`` prints.
    """

    RECORD_VARIABLE: ClassVar[str] = "HSCAFFOLD_OPENCODE_STAND_IN_RECORD"
    MODE_VARIABLE: ClassVar[str] = "HSCAFFOLD_OPENCODE_STAND_IN_MODE"
    ANSWER: ClassVar[str] = "The stand-in work is done."
    VERSION: ClassVar[str] = "stand-in 1.0.0"

    ############################
    # Internal Helpers Methods #
    ############################

    def _record(self, arguments: List[str], stdin_text: str) -> None:
        path = os.environ.get(self.RECORD_VARIABLE)
        if not path:
            return
        entry = {"arguments": arguments, "stdin": stdin_text}
        with Path(path).open("a", encoding="utf-8") as record:
            record.write(json.dumps(entry) + "\n")

    def _events(self) -> List[JsonValue]:
        return [
            {"type": "step_start", "part": {}},
            {"type": "text", "part": {"type": "text", "text": self.ANSWER}},
            {"type": "step_finish", "part": {"tokens": {"input": 10, "output": 5}}},
        ]

    def _text(self) -> str:
        match os.environ.get(self.MODE_VARIABLE, "answer"):
            case "answer":
                return "".join(json.dumps(event) + "\n" for event in self._events())
            case "malformed":
                return "this is not an answer {"
            case "error":
                return json.dumps({"type": "error", "error": {"message": "The stand-in failed."}}) + "\n"
            case _:
                return ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self, arguments: List[str]) -> None:
        if arguments == ["--version"]:
            sys.stdout.write(self.VERSION + "\n")
            return
        self._record(arguments, sys.stdin.read())
        sys.stdout.write(self._text())
        sys.stdout.flush()
