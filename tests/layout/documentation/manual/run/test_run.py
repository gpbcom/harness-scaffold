from __future__ import annotations

# Standard library imports
from importlib.metadata import version
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from tests.layout.documentation.manual.mask.mask import OutputMask
from tests.layout.documentation.manual.sandbox.sandbox import ManualSandbox
from tests.layout.documentation.manual.transcript.transcript import ManualTranscript


class TestManualRun:
    def test_every_console_block_runs_hscaffold(self) -> None:
        assert [line for path in ManualTranscript.pages() for line in ManualTranscript(path).foreign()] == []

    def test_no_shell_block_runs_hscaffold(self) -> None:
        assert [line for path in ManualTranscript.pages() for line in ManualTranscript(path).shell_commands()] == []

    @pytest.mark.parametrize("path", ManualTranscript.pages(), ids=[path.stem for path in ManualTranscript.pages()])
    def test_the_commands_of_a_page_print_what_the_page_shows(self, tmp_path: Path, path: Path) -> None:
        commands = ManualTranscript(path).commands()
        if not commands:
            return
        sandbox = ManualSandbox(tmp_path).create()
        mask = OutputMask(sandbox.root, sandbox.home, version("harness-scaffold"))
        mismatches: List[str] = []
        for command in commands:
            actual = mask.mask(sandbox.run(command.arguments).output())
            expected = mask.mask(command.expected)
            if actual != expected:
                mismatches.append(
                    f"{command.page}:{command.line}: $ {command.text}\n"
                    f"--- expected ---\n{expected}\n--- actual ---\n{actual}"
                )
        assert not mismatches, "\n\n".join(mismatches)
