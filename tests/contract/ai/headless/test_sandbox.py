from __future__ import annotations

# Standard library imports
import asyncio
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.agent.factory.factory import AgentRunFactory
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.extension.adapter.ai.claude.claude import ClaudeCodeAdapter
from hscaffold.extension.adapter.ai.claude.sandbox.sandbox import ClaudeCodeSandbox
from hscaffold.extension.adapter.ai.codex.codex import CodexAdapter
from hscaffold.extension.adapter.ai.tool import AiToolAdapter
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.extension.adapter.ai.run.sandbox.sandbox import SandboxPolicy


class TestHeadlessSandbox:
    CLAUDE_CASE = {"id": "claude-code", "executable": "claude"}
    CODEX_CASE = {"id": "codex", "executable": "codex"}
    SETTINGS = {
        "sandbox": {
            "allowUnsandboxedCommands": False,
            "enabled": True,
            "network": {"allowedDomains": ["github.com"]},
        }
    }

    def _arguments(
        self, adapter: AiToolAdapter, kind: AgentKind, worktree_folder: Path, record_path: Path
    ) -> List[str]:
        request = AgentRunRequestBuilder().build("K01", kind, "Do the work.", str(worktree_folder), 60)
        request = request.model_copy(update={"sandbox": SandboxPolicy(hosts=["github.com"])})
        asyncio.run(AgentRunFactory(adapter, request).create().execute())
        calls = record_path.read_text(encoding="utf-8").splitlines()
        assert len(calls) == 1
        return [str(argument) for argument in json.loads(calls[0])["arguments"]]

    @pytest.mark.parametrize("tool_case", [CLAUDE_CASE], ids=["claude-code"])
    def test_a_writing_run_of_claude_code_passes_the_sandbox_settings_to_that_run(
        self,
        tool_case: Dict[str, str],
        stand_in_executable: str,
        claude_sandbox: ClaudeCodeSandbox,
        record_path: Path,
        worktree_folder: Path,
    ) -> None:
        adapter = ClaudeCodeAdapter(executable=stand_in_executable, sandbox=claude_sandbox)

        arguments = self._arguments(adapter, AgentKind.IMPLEMENTER, worktree_folder, record_path)

        assert arguments[-4:-1] == ["--allowedTools", "Read,Grep,Glob,Edit,Write,Bash", "--settings"]
        assert json.loads(arguments[-1]) == self.SETTINGS

    @pytest.mark.parametrize("tool_case", [CLAUDE_CASE], ids=["claude-code"])
    @pytest.mark.parametrize("kind", [AgentKind.PLANNER, AgentKind.REVIEWER])
    def test_a_read_only_run_of_claude_code_passes_no_settings(
        self,
        tool_case: Dict[str, str],
        stand_in_executable: str,
        claude_sandbox: ClaudeCodeSandbox,
        record_path: Path,
        worktree_folder: Path,
        kind: AgentKind,
    ) -> None:
        adapter = ClaudeCodeAdapter(executable=stand_in_executable, sandbox=claude_sandbox)

        arguments = self._arguments(adapter, kind, worktree_folder, record_path)

        assert "--settings" not in arguments
        assert "--allowedTools" in arguments

    @pytest.mark.parametrize("tool_case", [CODEX_CASE], ids=["codex"])
    @pytest.mark.parametrize(
        ("kind", "mode"),
        [(AgentKind.PLANNER, "read-only"), (AgentKind.IMPLEMENTER, "workspace-write")],
    )
    def test_the_codex_sandbox_is_unchanged(
        self,
        tool_case: Dict[str, str],
        stand_in_executable: str,
        record_path: Path,
        worktree_folder: Path,
        kind: AgentKind,
        mode: str,
    ) -> None:
        adapter = CodexAdapter(executable=stand_in_executable)

        arguments = self._arguments(adapter, kind, worktree_folder, record_path)

        assert arguments[arguments.index("--sandbox") + 1] == mode
        assert "--settings" not in arguments
