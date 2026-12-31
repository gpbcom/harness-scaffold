from __future__ import annotations

import asyncio
from pathlib import Path
from typing import List

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.check import DoctorCheck
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from hscaffold.module.lifecycle.doctor.length.length import InstructionLength
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, install
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

ABSENT = "hscaffold-absent-tool"
DETAIL = "201 lines, more than the 200 lines claude-code asks for"


def _write(root: Path, name: str, lines: int) -> None:
    """Write a file of the given number of lines below a root."""
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("line\n" * lines, encoding="utf-8")


def _checks(root: Path, adapter: AiToolAdapter) -> List[DoctorCheck]:
    """Check the instruction files of one adapter at the project scope of a root."""
    (root / "harness.yaml").write_text(HARNESS_YAML.replace("claude-code", adapter.ID), encoding="utf-8")
    config = HarnessConfigFile().load(root / "harness.yaml")
    return InstructionLength().checks(config, [adapter], AiToolScope.PROJECT, root, CheckSection.PROJECT_SCOPE)


class TestInstructionLength:
    @pytest.mark.parametrize("name", ["CLAUDE.md", ".claude/rules/index.md"])
    def test_a_file_of_201_lines_is_one_warning(self, tmp_path: Path, name: str) -> None:
        _write(tmp_path, name, 201)
        checks = _checks(tmp_path, ClaudeCodeAdapter())
        assert [(check.section, check.status, check.subject, check.detail) for check in checks] == [
            (CheckSection.PROJECT_SCOPE, CheckStatus.WARN, name, DETAIL)
        ]

    def test_a_file_of_200_lines_is_not_warned(self, tmp_path: Path) -> None:
        _write(tmp_path, "CLAUDE.md", 200)
        assert _checks(tmp_path, ClaudeCodeAdapter()) == []

    def test_a_missing_file_is_not_warned(self, tmp_path: Path) -> None:
        assert _checks(tmp_path, ClaudeCodeAdapter()) == []

    def test_a_tool_with_no_line_limit_is_not_warned(self, tmp_path: Path) -> None:
        _write(tmp_path, "AGENTS.md", 1000)
        assert _checks(tmp_path, CodexAdapter()) == []

    def test_the_doctor_warns_of_a_long_file_in_the_project_scope(self, roots: ScopeRoots) -> None:
        (roots.project / "harness.yaml").write_text(HARNESS_YAML, encoding="utf-8")
        install(roots.project, AiToolScope.PROJECT, {"CLAUDE.md": b"line\n" * 201})
        lookup = FixedLookup({"claude-code": ClaudeCodeAdapter(executable=ABSENT)}, roots.project / "templates")
        console = TerminalConsole(probe=TtyProbe(interactive=False))
        doctor = Doctor(roots, VERSION, lookup=lookup, console=console, git_host=False)
        diagnostic = asyncio.run(doctor.diagnose())
        found = [check for check in diagnostic.checks if check.detail == DETAIL]
        assert [(check.section, check.status, check.subject) for check in found] == [
            (CheckSection.PROJECT_SCOPE, CheckStatus.WARN, "CLAUDE.md")
        ]
