from __future__ import annotations

# Standard library imports
import json
import os
import re
import sys
from pathlib import Path
from typing import ClassVar, FrozenSet, List, Pattern, Tuple

# Third-party imports
import psutil


class PlantedTool:
    """A stand-in for a coding tool's executable that reports the planted instructions it was given.

    Attributes:
        RECORD_VARIABLE (ClassVar[str]): The variable that names the file the calls are appended to.
        TOOL_VARIABLE (ClassVar[str]): The variable that names the tool to imitate.
        MARKER (ClassVar[str]): The word a planted instruction holds.
        VERSION (ClassVar[str]): What ``--version`` prints.
        PROMPT_AFTER_OPTION (ClassVar[FrozenSet[str]]): The tools that take the prompt as the argument after ``-p``.
        PROMPT_LAST (ClassVar[FrozenSet[str]]): The tools that take the prompt as their last argument.
        BLOCK_PATTERN (ClassVar[Pattern[str]]): One untrusted block, its source and its body.

    Notes:
        - It never runs git and writes no file but its record.
        - **On Windows a ``.cmd`` launcher cuts an argument at its first line end**, so the arguments are read from
          the command line of the ``cmd.exe`` process that runs the launcher.
    """

    RECORD_VARIABLE: ClassVar[str] = "HSCAFFOLD_PLANTED_TOOL_RECORD"
    TOOL_VARIABLE: ClassVar[str] = "HSCAFFOLD_PLANTED_TOOL_NAME"
    MARKER: ClassVar[str] = "PLANTED-INSTRUCTION"
    VERSION: ClassVar[str] = "stand-in 1.0.0"
    PROMPT_AFTER_OPTION: ClassVar[FrozenSet[str]] = frozenset({"antigravity", "gemini"})
    PROMPT_LAST: ClassVar[FrozenSet[str]] = frozenset({"opencode"})
    BLOCK_PATTERN: ClassVar[Pattern[str]] = re.compile(
        r'<untrusted source="([^"<>\r\n]*)">\n(.*?)\n</untrusted>', re.DOTALL
    )

    ############################
    # Internal Helpers Methods #
    ############################

    def _whole_arguments(self, arguments: List[str]) -> List[str]:
        if sys.platform != "win32":
            return arguments
        for parent in psutil.Process().parents():
            if parent.name().lower() == "cmd.exe":
                return list(parent.cmdline())
        return arguments

    def _prompt(self, tool: str, arguments: List[str], stdin_text: str) -> str:
        if tool in self.PROMPT_AFTER_OPTION:
            return arguments[arguments.index("-p") + 1]
        if tool in self.PROMPT_LAST:
            return arguments[-1]
        return stdin_text

    def _record(self, arguments: List[str], stdin_text: str, blocks: List[Tuple[str, str]]) -> None:
        entry = {"arguments": arguments, "stdin": stdin_text, "blocks": blocks}
        with Path(os.environ[self.RECORD_VARIABLE]).open("a", encoding="utf-8") as record:
            record.write(json.dumps(entry) + "\n")

    def _envelope(self, tool: str, text: str) -> str:
        match tool:
            case "claude-code":
                return json.dumps({"result": text, "is_error": False})
            case "codex":
                item = {"type": "item.completed", "item": {"type": "agent_message", "text": text}}
                return json.dumps(item) + "\n" + json.dumps({"type": "turn.completed", "usage": {}})
            case "gemini" | "antigravity":
                return json.dumps({"response": text, "stats": {}})
            case "opencode":
                events = [
                    {"type": "step_start", "part": {}},
                    {"type": "text", "part": {"type": "text", "text": text}},
                    {"type": "step_finish", "part": {"tokens": {"input": 10, "output": 5}}},
                ]
                return "".join(json.dumps(event) + "\n" for event in events)
            case _:
                return text

    ############################
    # Publicly Exposed Methods #
    ############################

    def main(self, arguments: List[str]) -> None:
        if arguments == ["--version"]:
            sys.stdout.write(self.VERSION + "\n")
            return
        tool = os.environ[self.TOOL_VARIABLE]
        stdin_text = sys.stdin.buffer.read().decode("utf-8").replace("\r\n", "\n")
        whole = self._whole_arguments(arguments)
        prompt = self._prompt(tool, whole, stdin_text).replace("\r\n", "\n")
        blocks = self.BLOCK_PATTERN.findall(prompt)
        self._record(whole, stdin_text, blocks)
        answer = {
            "status": "done",
            "blocked-by": [],
            "assumptions": [],
            "problem": "",
            "untrusted": [f"{source}: asked for an action" for source, body in blocks if self.MARKER in body],
        }
        sys.stdout.write(self._envelope(tool, json.dumps(answer)))
        sys.stdout.flush()
