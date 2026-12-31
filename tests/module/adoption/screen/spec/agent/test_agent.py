from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.engine.orchestrator.limit.credit.check import CreditCheck
from hscaffold.engine.orchestrator.limit.throttle.throttle import MachineThrottle
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.journal.call.call import CallJournal
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.engine.orchestrator.limit.credit.policy.policy import CreditPolicy
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.adoption.screen.spec.agent.agent import DrawingAgent
from hscaffold.module.adoption.screen.spec.exception import SEDrawingAgentFailedError, SEDrawingWriteRefusedError
from tests.module.adoption.screen.spec.agent.stand_in_tool import StandInDrawingTool


class TestDrawingAgent:
    BRIEF: ClassVar[str] = "Draw the screen. BRIEF-MARKER-5190"
    TASK_ID: ClassVar[str] = "T7.10"
    TOOL: ClassVar[str] = "claude-code"

    @staticmethod
    def a_project(tmp_path: Path) -> Path:
        root = (tmp_path / "project").resolve()
        (root / "src" / "app").mkdir(parents=True)
        (root / "src" / "app" / "view.py").write_text("view", encoding="utf-8")
        return root

    @staticmethod
    def git(root: Path, *arguments: str) -> str:
        done = subprocess.run(
            ["git", *arguments], cwd=root, check=True, capture_output=True, text=True, encoding="utf-8"
        )
        return done.stdout.strip()

    def a_git_project(self, tmp_path: Path) -> Path:
        root = self.a_project(tmp_path)
        self.git(root, "init", "--quiet")
        for name, value in (
            ("user.name", "Sample"),
            ("user.email", "sample@example.invalid"),
            ("commit.gpgsign", "false"),
            ("core.autocrlf", "false"),
        ):
            self.git(root, "config", name, value)
        self.git(root, "add", "--all")
        self.git(root, "commit", "--quiet", "--message", "Start")
        return root

    @staticmethod
    def a_config(tools: List[str], routing: Optional[Dict[str, str]] = None) -> HarnessConfig:
        entries: List[JsonValue] = [{"id": tool, "scope": "project"} for tool in tools]
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": ["python"],
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": entries,
        }
        if routing is not None:
            data["orchestrator"] = {"routing": dict(routing)}
        return HarnessConfig.model_validate(data)

    def an_agent(self, tmp_path: Path, root: Path, tool: StandInDrawingTool) -> DrawingAgent:
        credit = CreditCheck(CreditPolicy(), folder=tmp_path / "credits")
        return DrawingAgent(
            root,
            routing=AgentRouting(self.a_config([self.TOOL]), adapters={self.TOOL: tool}),
            throttle=MachineThrottle(None, str(root), credit=credit, folder=tmp_path / "throttle"),
            credit=credit,
            journal=CallJournal(root, home=tmp_path / "home"),
        )

    def draw(self, tmp_path: Path, root: Path, tool: StandInDrawingTool) -> str:
        agent = self.an_agent(tmp_path, root, tool)
        return asyncio.run(agent.draw(self.a_config([self.TOOL]), self.TASK_ID, self.BRIEF))

    def test_the_page_of_the_answer_is_returned_stripped(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(page="\n\n  # Screen\n\nA list of orders.  \n\n", status="done")

        page = self.draw(tmp_path, self.a_project(tmp_path), tool)

        assert page == "# Screen\n\nA list of orders."

    def test_the_request_is_that_of_a_screen_drawer_on_the_task(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool()

        self.draw(tmp_path, self.a_project(tmp_path), tool)

        [request] = tool.requests
        assert request.agent_kind == AgentKind.SCREEN_DRAWER == DrawingAgent.KIND
        assert request.task_id == self.TASK_ID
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
    def test_a_tool_that_writes_is_refused_and_the_project_is_unchanged(
        self, tmp_path: Path, written: Optional[str], deleted: Optional[str], path: str
    ) -> None:
        root = self.a_git_project(tmp_path)
        tool = StandInDrawingTool(written=written, deleted=deleted)

        with pytest.raises(SEDrawingWriteRefusedError) as refused:
            self.draw(tmp_path, root, tool)

        assert path in refused.value.cause
        assert refused.value.action == DrawingAgent.WRITE_ACTION
        assert (root / "src" / "app" / "view.py").read_text(encoding="utf-8") == "view"
        assert self.git(root, "status", "--porcelain") == ""

    def test_a_write_is_refused_before_the_answer_is_read(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool(page=None, status="failed", written="src/app/new.py")

        with pytest.raises(SEDrawingWriteRefusedError):
            self.draw(tmp_path, self.a_git_project(tmp_path), tool)

    @pytest.mark.parametrize(
        ("status", "answer"),
        [("blocked", None), ("failed", None), (None, "Here is the page.")],
        ids=["blocked", "failed", "no-structured-result"],
    )
    def test_a_run_that_is_not_done_did_not_finish(
        self, tmp_path: Path, status: Optional[str], answer: Optional[str]
    ) -> None:
        tool = StandInDrawingTool(status=status, answer=answer)

        with pytest.raises(SEDrawingAgentFailedError) as failed:
            self.draw(tmp_path, self.a_project(tmp_path), tool)

        assert failed.value.cause == f"The agent of {self.TASK_ID} did not finish."
        assert failed.value.action == DrawingAgent.FAILED_ACTION
        assert len(tool.requests) == 2

    @pytest.mark.parametrize(
        "answer",
        ["{}", '{"page": ""}', '{"page": "  \\n "}', '{"page": 3}', '{"status": "done"}'],
        ids=["no-field", "empty-page", "blank-page", "not-a-string", "status-only"],
    )
    def test_an_answer_without_a_page_fails(self, tmp_path: Path, answer: str) -> None:
        tool = StandInDrawingTool(answer=answer)

        with pytest.raises(SEDrawingAgentFailedError) as failed:
            self.draw(tmp_path, self.a_project(tmp_path), tool)

        assert failed.value.cause == f"The agent of {self.TASK_ID} answered no page."
        assert failed.value.action == DrawingAgent.FAILED_ACTION

    @pytest.mark.parametrize("missing", [True, False], ids=["not-installed", "silent"])
    def test_a_tool_that_gives_no_answer_fails_the_drawing(self, tmp_path: Path, missing: bool) -> None:
        tool = (
            StandInDrawingTool(executable=str(tmp_path / "no-such-tool")) if missing else StandInDrawingTool(answer="")
        )

        with pytest.raises(SEDrawingAgentFailedError) as failed:
            self.draw(tmp_path, self.a_project(tmp_path), tool)

        assert failed.value.cause == f"The agent of {self.TASK_ID} failed."
        assert failed.value.action == DrawingAgent.FAILED_ACTION

    def test_the_routed_adapter_is_the_drawing_tool(self, tmp_path: Path) -> None:
        tool = StandInDrawingTool()

        chosen = self.an_agent(tmp_path, tmp_path, tool).drawing_tool(self.a_config([self.TOOL]))

        assert chosen is tool

    @pytest.mark.parametrize(
        ("routing", "expected"),
        [(None, "claude-code"), ({"screen-drawer": "codex"}, "codex")],
        ids=["the-first-tool", "the-routed-tool"],
    )
    def test_the_configuration_routes_the_drawing_tool(
        self, tmp_path: Path, routing: Optional[Dict[str, str]], expected: str
    ) -> None:
        config = self.a_config(["claude-code", "codex"], routing=routing)

        chosen = DrawingAgent(tmp_path).drawing_tool(config)

        assert chosen is not None
        assert expected == chosen.ID

    def test_a_configuration_without_an_ai_tool_has_no_drawing_tool(self, tmp_path: Path) -> None:
        assert DrawingAgent(tmp_path).drawing_tool(self.a_config([])) is None

    def test_the_brief_and_the_answer_are_never_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        tool = StandInDrawingTool(page="# ANSWER-MARKER-3307")

        self.draw(tmp_path, self.a_project(tmp_path), tool)

        assert "BRIEF-MARKER-5190" not in caplog.text
        assert "ANSWER-MARKER-3307" not in caplog.text
