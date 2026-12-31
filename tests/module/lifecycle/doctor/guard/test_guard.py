from __future__ import annotations

import asyncio
from typing import Type

import pytest

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.cursor.cursor import CursorAdapter
from hscaffold.extension.adapter.ai.gemini.gemini import GeminiAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.module.lifecycle.doctor.check.enums import CheckSection, CheckStatus
from hscaffold.model.module.lifecycle.doctor.diagnostic.diagnostic import Diagnostic
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.module.lifecycle.doctor.doctor import Doctor
from tests.module.lifecycle.doctor.helpers import HARNESS_YAML, VERSION, install
from tests.module.lifecycle.fixed_lookup import FixedLookup
from tests.module.lifecycle.tty import TtyProbe

ABSENT = "hscaffold-absent-tool"
DETAIL = "The tool has no setting that refuses an action when a guard hook fails or times out."


def _diagnose(roots: ScopeRoots, adapter: AiToolAdapter) -> Diagnostic:
    """Diagnose an installed project that chose the given tool."""
    text = HARNESS_YAML.replace("claude-code", adapter.ID)
    (roots.project / "harness.yaml").write_text(text, encoding="utf-8")
    install(roots.project, AiToolScope.PROJECT)
    lookup = FixedLookup({adapter.ID: adapter}, roots.project / "templates")
    console = TerminalConsole(probe=TtyProbe(interactive=False))
    doctor = Doctor(roots, VERSION, lookup=lookup, console=console, git_host=False)
    return asyncio.run(doctor.diagnose())


class TestDoctorGuard:
    @pytest.mark.parametrize("tool", [CodexAdapter, GeminiAdapter])
    def test_a_tool_whose_guard_cannot_fail_closed_is_one_warning(
        self, roots: ScopeRoots, tool: Type[AiToolAdapter]
    ) -> None:
        diagnostic = _diagnose(roots, tool(executable=ABSENT))
        found = [check for check in diagnostic.checks if check.detail == DETAIL]
        assert [(check.section, check.status, check.subject) for check in found] == [
            (CheckSection.PROJECT_SCOPE, CheckStatus.WARN, tool.ID)
        ]

    @pytest.mark.parametrize("tool", [ClaudeCodeAdapter, CursorAdapter])
    def test_a_tool_whose_guard_fails_closed_is_not_warned(self, roots: ScopeRoots, tool: Type[AiToolAdapter]) -> None:
        diagnostic = _diagnose(roots, tool(executable=ABSENT))
        assert tool.ID in [check.subject for check in diagnostic.checks]
        assert [check for check in diagnostic.checks if check.detail == DETAIL] == []
