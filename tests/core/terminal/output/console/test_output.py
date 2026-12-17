from __future__ import annotations

import os
import re
import subprocess
import sys
from typing import ClassVar, Dict, List, Pattern, Tuple

import pytest


class TestConsoleOutput:
    SCRIPT: ClassVar[str] = (
        "from hscaffold.core.terminal.output.console.console import TerminalConsole\n"
        "from hscaffold.core.terminal.output.theme.enums import LineKind\n"
        "console = TerminalConsole()\n"
        "console.header('init', 'Create a project')\n"
        "for kind in LineKind:\n"
        "    console.line(kind, 'done' if kind == LineKind.DONE else 'text')\n"
        "console.text('C:\\\\Users\\\\Zoë\\\\projet')\n"
    )
    CLEARED: ClassVar[Tuple[str, ...]] = ("NO_COLOR", "CI", "TERM", "PYTHONIOENCODING")
    LONE_RETURN: ClassVar[Pattern[bytes]] = re.compile(b"\r(?!\n)")
    OUTPUT_CASES: ClassVar[List[Dict[str, str]]] = [
        {},
        {"NO_COLOR": "1"},
        {"PYTHONIOENCODING": "ascii"},
        {"PYTHONIOENCODING": "cp1252"},
    ]
    COMMAND_CASES: ClassVar[List[Dict[str, str]]] = [
        {},
        {"NO_COLOR": "1"},
        {"TERM": "dumb"},
        {"GITHUB_ACTIONS": "true"},
        {"GITHUB_ACTIONS": "true", "NO_COLOR": "1"},
    ]

    def _environment(self, extra: Dict[str, str]) -> Dict[str, str]:
        environment = {key: value for key, value in os.environ.items() if key not in self.CLEARED}
        environment.update(extra)
        return environment

    def _run(self, arguments: List[str], extra: Dict[str, str]) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [sys.executable, *arguments], capture_output=True, timeout=60, env=self._environment(extra), check=False
        )

    @pytest.mark.parametrize("extra", OUTPUT_CASES)
    def test_a_piped_console_writes_plain_bytes_whatever_the_variables_and_encoding(
        self, extra: Dict[str, str]
    ) -> None:
        result = self._run(["-c", self.SCRIPT], extra)
        assert result.returncode == 0, result.stderr
        assert b"\x1b" not in result.stdout
        assert self.LONE_RETURN.search(result.stdout) is None
        assert b"[ok] done" in result.stdout
        if extra.get("PYTHONIOENCODING") == "ascii":
            assert all(byte < 0x80 for byte in result.stdout)

    @pytest.mark.parametrize("flag", ["--help", "--version"])
    @pytest.mark.parametrize("extra", COMMAND_CASES)
    def test_a_piped_command_writes_no_escape_and_no_lone_return(self, flag: str, extra: Dict[str, str]) -> None:
        code = "from hscaffold.command.hscaffold import HscaffoldCommand; HscaffoldCommand.main()"
        result = self._run(["-c", code, flag], extra)
        assert result.returncode == 0, result.stderr
        assert b"\x1b" not in result.stdout
        assert self.LONE_RETURN.search(result.stdout) is None
