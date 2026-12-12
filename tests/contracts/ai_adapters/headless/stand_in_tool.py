from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import ClassVar, Dict, List


class StandInTool:
    """A stand-in for a coding tool's executable: it records its call and prints a canned answer.

    Attributes:
        RECORD_VARIABLE (ClassVar[str]): The variable that names the file the calls are appended to.
        MODE_VARIABLE (ClassVar[str]): The variable that names the answer to print.
        TOOL_VARIABLE (ClassVar[str]): The variable that names the tool to imitate.
        ANSWER (ClassVar[str]): The canned answer text.
        VERSION (ClassVar[str]): What ``--version`` prints.
    """

    RECORD_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_RECORD"
    MODE_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_MODE"
    TOOL_VARIABLE: ClassVar[str] = "HSCAFFOLD_STAND_IN_TOOL"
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

    def _answers(self) -> Dict[str, str]:
        envelope = json.dumps({"response": self.ANSWER, "stats": {}})
        claude = json.dumps({"result": self.ANSWER, "is_error": False})
        event = {"type": "item.completed", "item": {"type": "agent_message", "text": self.ANSWER}}
        codex = json.dumps(event) + "\n" + json.dumps({"type": "turn.completed", "usage": {}})
        return {"claude-code": claude, "codex": codex, "gemini": envelope, "cursor": self.ANSWER}

    def _text(self) -> str:
        mode = os.environ.get(self.MODE_VARIABLE, "answer")
        tool = os.environ.get(self.TOOL_VARIABLE, "claude-code")
        match mode:
            case "answer":
                return self._answers()[tool]
            case "malformed":
                return "   \n" if tool == "cursor" else "this is not an answer {"
            case _:
                return ""

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self, arguments: List[str]) -> None:
        if arguments == ["--version"]:
            sys.stdout.write(self.VERSION + "\n")
            return
        stdin_text = sys.stdin.read()
        self._record(arguments, stdin_text)
        sys.stdout.write(self._text())
        sys.stdout.flush()
