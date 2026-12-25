from __future__ import annotations

# Standard library imports
import json
import os
import sys
from pathlib import Path
from typing import ClassVar, Dict, List, Tuple


class PackStandInTool:
    """A stand-in for every coding tool's executable: it records its call and prints a canned answer.

    Attributes:
        RECORD_VARIABLE (ClassVar[str]): The variable that names the file the calls are appended to.
        TOOL_VARIABLE (ClassVar[str]): The variable that names the tool to imitate.
        TOOLS (ClassVar[Tuple[str, ...]]): The adapters the stand-in can answer.
        ANSWER (ClassVar[str]): The canned answer text.
        VERSION (ClassVar[str]): What ``--version`` prints.
        UNKNOWN_EXIT_CODE (ClassVar[int]): The exit code for a tool the stand-in cannot answer.
    """

    RECORD_VARIABLE: ClassVar[str] = "HSCAFFOLD_PACK_STAND_IN_RECORD"
    TOOL_VARIABLE: ClassVar[str] = "HSCAFFOLD_PACK_STAND_IN_TOOL"
    TOOLS: ClassVar[Tuple[str, ...]] = ("antigravity", "claude-code", "codex", "cursor", "gemini", "opencode")
    ANSWER: ClassVar[str] = "The stand-in work is done."
    VERSION: ClassVar[str] = "stand-in 1.0.0"
    UNKNOWN_EXIT_CODE: ClassVar[int] = 2

    ############################
    # Internal Helpers Methods #
    ############################

    def _record(self, tool: str, arguments: List[str], stdin_text: str) -> None:
        path = os.environ.get(self.RECORD_VARIABLE)
        if not path:
            return
        entry = {"tool": tool, "arguments": arguments, "stdin": stdin_text}
        with Path(path).open("a", encoding="utf-8") as record:
            record.write(json.dumps(entry) + "\n")

    def _answers(self) -> Dict[str, str]:
        envelope = json.dumps({"response": self.ANSWER, "stats": {}})
        claude = json.dumps({"result": self.ANSWER, "is_error": False})
        event = {"type": "item.completed", "item": {"type": "agent_message", "text": self.ANSWER}}
        codex = json.dumps(event) + "\n" + json.dumps({"type": "turn.completed", "usage": {}})
        text = {"type": "text", "part": {"type": "text", "text": self.ANSWER}}
        opencode = json.dumps(text) + "\n" + json.dumps({"type": "step_finish", "part": {}})
        return {
            "antigravity": envelope,
            "claude-code": claude,
            "codex": codex,
            "cursor": self.ANSWER,
            "gemini": envelope,
            "opencode": opencode,
        }

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self, arguments: List[str]) -> None:
        if arguments == ["--version"]:
            sys.stdout.write(self.VERSION + "\n")
            return
        tool = os.environ.get(self.TOOL_VARIABLE, "")
        self._record(tool, arguments, sys.stdin.read())
        answers = self._answers()
        if tool not in answers:
            sys.stderr.write(f"The stand-in cannot answer the tool {tool!r}.\n")
            sys.exit(self.UNKNOWN_EXIT_CODE)
        sys.stdout.write(answers[tool])
        sys.stdout.flush()
