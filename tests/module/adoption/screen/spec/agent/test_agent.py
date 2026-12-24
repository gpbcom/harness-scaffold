from __future__ import annotations

# Standard library imports
import asyncio
import logging
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentTier
from hscaffold.module.adoption.screen.spec.agent.agent import DrawingAgent
from hscaffold.module.adoption.screen.spec.exception import SEDrawingAgentFailedError, SEDrawingWriteRefusedError
from tests.module.adoption.screen.spec.agent.stand_in_tool import StandInDrawingTool


class TestDrawingAgent:
    BRIEF: ClassVar[str] = "Draw the screen. BRIEF-MARKER-5190"
    TASK_ID: ClassVar[str] = "T7.10"

    @staticmethod
    def a_project(root: Path) -> Path:
        (root / "src" / "app").mkdir(parents=True)
        (root / "src" / "app" / "view.py").write_text("view", encoding="utf-8")
        (root / ".git").mkdir()
        return root

    @staticmethod
    def a_config(tools: List[str]) -> HarnessConfig:
        entries: List[Dict[str, JsonValue]] = [{"id": tool, "scope": "project"} for tool in tools]
        return HarnessConfig.model_validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": entries,
            }
        )

    def draw(self, root: Path, tool: StandInDrawingTool) -> str:
        return asyncio.run(DrawingAgent(root, adapter=tool).draw(tool, self.TASK_ID, self.BRIEF))

    def test_the_page_of_the_answer_is_returned_stripped(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(page="\n\n  # Screen\n\nA list of orders.  \n\n")

        page = self.draw(self.a_project(tmp_path), tool)

        assert page == "# Screen\n\nA list of orders."

    def test_the_run_is_given_only_the_read_only_tools_and_the_task(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool()

        self.draw(self.a_project(tmp_path), tool)

        [request] = tool.requests
        assert request.tools == list(AgentRunRequestBuilder.READ_ONLY_TOOLS)
        assert request.task_id == self.TASK_ID
        assert request.tier == AgentTier.MID
        assert request.worktree == str(tmp_path)
        assert request.timeout_s == DrawingAgent.TIMEOUT_S == 1800
        assert "BRIEF-MARKER-5190" in request.prompt

    @pytest.mark.parametrize(
        ("written", "deleted", "path"),
        [
            ("src/app/new.py", None, "src/app/new.py"),
            ("src/app/view.py", None, "src/app/view.py"),
            (None, "src/app/view.py", "src/app/view.py"),
        ],
        ids=["a-new-file", "a-changed-file", "a-deleted-file"],
    )
    def test_a_tool_that_changes_the_project_is_refused_naming_the_path(
        self, tmp_path: Path, written: Optional[str], deleted: Optional[str], path: str
    ) -> None:
        tool = StandInDrawingTool(written=written, deleted=deleted)

        with pytest.raises(SEDrawingWriteRefusedError) as refused:
            self.draw(self.a_project(tmp_path), tool)

        assert path in refused.value.cause

    def test_a_write_is_refused_before_the_answer_is_read(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(page=None, status="failed", written="src/app/new.py")

        with pytest.raises(SEDrawingWriteRefusedError):
            self.draw(self.a_project(tmp_path), tool)

    def test_a_change_below_the_git_folder_is_ignored(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(written=".git/index")

        page = self.draw(self.a_project(tmp_path), tool)

        assert page == "# Screen"

    @pytest.mark.parametrize(
        ("page", "status", "answer"),
        [
            (None, None, None),
            ("", None, None),
            ("  \n ", None, None),
            (None, None, '{"page": 3}'),
            (None, None, "Here is the page."),
            (None, None, ""),
            ("# Screen", "blocked", None),
            ("# Screen", "failed", None),
        ],
        ids=["no-page", "empty-page", "blank-page", "not-a-string", "not-json", "silent", "blocked", "failed"],
    )
    def test_a_run_without_a_usable_page_fails(
        self, tmp_path: Path, page: Optional[str], status: Optional[str], answer: Optional[str]
    ) -> None:
        tool = StandInDrawingTool(page=page, status=status, answer=answer)

        with pytest.raises(SEDrawingAgentFailedError):
            self.draw(self.a_project(tmp_path), tool)

    def test_a_tool_that_is_not_installed_fails_the_drawing(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(executable=str(tmp_path / "no-such-tool"))

        with pytest.raises(SEDrawingAgentFailedError):
            self.draw(self.a_project(tmp_path), tool)

    def test_a_run_past_its_timeout_fails_the_drawing(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setattr(DrawingAgent, "TIMEOUT_S", 1)
        tool = StandInDrawingTool(sleep_s=30)

        with pytest.raises(SEDrawingAgentFailedError):
            self.draw(self.a_project(tmp_path), tool)

    def test_the_adapter_passed_in_is_the_drawing_tool(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool()

        chosen = DrawingAgent(tmp_path, adapter=tool).drawing_tool(self.a_config(["claude-code"]))

        assert chosen is tool

    def test_the_first_configured_tool_is_the_drawing_tool(self, tmp_path: Path) -> None:
        chosen = DrawingAgent(tmp_path).drawing_tool(self.a_config(["claude-code", "codex"]))

        assert chosen is not None
        assert chosen.ID == "claude-code"

    def test_a_tool_of_global_scope_is_never_the_drawing_tool(self, tmp_path: Path) -> None:
        config = self.a_config(["codex", "claude-code"])
        machine, project = config.ai_tools
        mixed = config.model_copy(
            update={"ai_tools": [machine.model_copy(update={"scope": AiToolScope.GLOBAL}), project]}
        )
        only_global = config.model_copy(update={"ai_tools": [mixed.ai_tools[0]]})

        chosen = DrawingAgent(tmp_path).drawing_tool(mixed)

        assert chosen is not None
        assert chosen.ID == "claude-code"
        assert DrawingAgent(tmp_path).drawing_tool(only_global) is None

    def test_a_configuration_without_an_ai_tool_has_no_drawing_tool(self, tmp_path: Path) -> None:
        assert DrawingAgent(tmp_path).drawing_tool(self.a_config([])) is None

    def test_the_brief_and_the_answer_are_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        tool = StandInDrawingTool(page="# ANSWER-MARKER-3307")

        self.draw(self.a_project(tmp_path), tool)

        assert "BRIEF-MARKER-5190" not in caplog.text
        assert "ANSWER-MARKER-3307" not in caplog.text
