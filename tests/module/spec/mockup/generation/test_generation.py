from __future__ import annotations

# Standard library imports
import asyncio
import logging
import subprocess
from pathlib import Path
from typing import ClassVar, Dict, List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.engine.orchestrator.routing.routing import AgentRouting
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.engine.orchestrator.worktree.scratch.exception import SEAgentWriteRefused
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.exception import SESpecMockupAgentFailed
from hscaffold.module.spec.mockup.generation.generation import MockupGeneration
from tests.module.spec.mockup.generation.stand_in_tool import StandInMockupTool


class TestMockupGeneration:
    HTML: ClassVar[str] = "<!DOCTYPE html><html><body><table>HTML-MARKER-7731</table></body></html>\n"
    BRIEF: ClassVar[str] = "Draw it. BRIEF-MARKER-5512"
    TASK: ClassVar[str] = "mockup-s-f6-01-empty-desktop-u05"

    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [{"id": "claude-code", "scope": "project"}],
            }
        )

    def _project(self, tmp_path: Path, git: bool = False) -> Path:
        root = tmp_path / "project"
        root.mkdir()
        (root / "README.md").write_text("# Sample\n", encoding="utf-8")
        if git:
            for arguments in (
                ["init", "--quiet"],
                ["config", "user.name", "Sample"],
                ["config", "user.email", "sample@example.invalid"],
                ["config", "commit.gpgsign", "false"],
                ["add", "--all"],
                ["commit", "--quiet", "--message", "Start"],
            ):
                subprocess.run(["git", *arguments], cwd=root, check=True, capture_output=True)
        return root

    def _files(self, root: Path) -> Dict[str, bytes]:
        return {
            path.relative_to(root).as_posix(): path.read_bytes()
            for path in root.rglob("*")
            if path.is_file() and ".git" not in path.relative_to(root).parts
        }

    def _generation(self, root: Path, tool: Optional[StandInMockupTool] = None) -> MockupGeneration:
        config = self._config()
        routing = AgentRouting(config, adapters={"claude-code": tool}) if tool else None
        return MockupGeneration(root, config, routing=routing)

    def _generate(self, root: Path, tool: StandInMockupTool) -> str:
        return asyncio.run(self._generation(root, tool).generate(self._mockup(), self.BRIEF))

    def _state(self) -> ScreenState:
        return ScreenState(
            screen="S-F6-01",
            owner="f06",
            state="empty",
            personas=["U05"],
            entities=["E-F6-01"],
            links=[],
            devices=["desktop"],
            images="generated",
            page="docs/specs/f06/s-f6-01-pipeline.md",
            line=12,
        )

    def _mockup(self, persona: Optional[str] = "U05") -> Mockup:
        return Mockup(
            path="docs/mockups/f06/states/s-f6-01-empty-desktop.html",
            screen="S-F6-01",
            state="empty",
            interface="web",
            device="desktop",
            persona=persona,
            sources="sha256:" + "a" * 64,
            generated_by="hscaffold 0.1.0",
        )

    def _brief(self, root: Path, persona: Optional[str] = "U05") -> str:
        sources: List[Path] = [root / "docs/specs/f06/s-f6-01-pipeline.md", root / "docs/specs/f06/e-f6-01.md"]
        return self._generation(root).brief(self._mockup(persona), self._state(), sources, "English")

    @pytest.mark.parametrize(
        "expected",
        [
            "S-F6-01",
            "empty",
            "desktop",
            "U05",
            "web",
            "English",
            "docs/mockups/f06/states/s-f6-01-empty-desktop.html",
            "html",
        ],
    )
    def test_the_brief_holds_each_value(self, tmp_path: Path, expected: str) -> None:
        assert expected in self._brief(tmp_path)

    def test_the_brief_lists_each_source_relative_to_the_root(self, tmp_path: Path) -> None:
        brief = self._brief(tmp_path)
        assert "docs/specs/f06/s-f6-01-pipeline.md\n" in brief + "\n"
        assert "docs/specs/f06/e-f6-01.md" in brief
        assert str(tmp_path) not in brief

    def test_the_brief_leaves_no_placeholder(self, tmp_path: Path) -> None:
        assert "{{" not in self._brief(tmp_path)

    def test_a_mockup_with_no_persona_is_drawn_for_every_persona_of_the_row(self, tmp_path: Path) -> None:
        assert "every persona of the row" in self._brief(tmp_path, persona=None)

    def test_a_read_only_drawer_returns_the_html_of_its_answer_unchanged(self, tmp_path: Path) -> None:
        assert self._generate(self._project(tmp_path), StandInMockupTool(self.HTML)) == self.HTML

    def test_the_call_asks_a_mockup_drawer_with_the_tools_of_its_kind(self, tmp_path: Path) -> None:
        tool = StandInMockupTool(self.HTML)

        self._generate(self._project(tmp_path), tool)

        [request] = tool.requests
        assert request.task_id == self.TASK
        assert request.agent_kind == AgentKind.MOCKUP_DRAWER
        assert request.tools == AgentRunRequestBuilder().tools_for(AgentKind.MOCKUP_DRAWER)

    def test_the_drawer_of_a_git_project_works_in_a_throwaway_worktree(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, git=True)
        tool = StandInMockupTool(self.HTML)

        self._generate(root, tool)

        worktree = Path(tool.requests[0].worktree)
        assert worktree.resolve() != root.resolve()
        assert not worktree.exists()

    def test_a_drawer_that_writes_a_file_is_refused_and_the_project_is_unchanged(self, tmp_path: Path) -> None:
        root = self._project(tmp_path, git=True)
        before = self._files(root)

        with pytest.raises(SESpecMockupAgentFailed) as caught:
            self._generate(root, StandInMockupTool(self.HTML, writes="mockup.html"))

        assert isinstance(caught.value.__cause__, SEAgentWriteRefused)
        assert caught.value.cause == f"The agent of {self.TASK} failed."
        assert caught.value.action == MockupGeneration.ACTION
        assert self._files(root) == before

    @pytest.mark.parametrize("html", ["", "   \n"])
    def test_an_answer_with_no_html_is_refused_after_a_second_attempt(self, tmp_path: Path, html: str) -> None:
        tool = StandInMockupTool(html)

        with pytest.raises(SESpecMockupAgentFailed) as caught:
            self._generate(self._project(tmp_path), tool)

        assert caught.value.cause == f"The agent of {self.TASK} answered no HTML."
        assert caught.value.action == MockupGeneration.ACTION
        assert len(tool.requests) == 2

    def test_a_failed_run_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SESpecMockupAgentFailed) as caught:
            self._generate(self._project(tmp_path), StandInMockupTool("", fail=True))

        assert caught.value.cause == f"The agent of {self.TASK} failed."
        assert caught.value.action == MockupGeneration.ACTION

    def test_neither_the_brief_nor_the_html_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)

        self._generate(self._project(tmp_path), StandInMockupTool(self.HTML))

        assert "BRIEF-MARKER-5512" not in caplog.text
        assert "HTML-MARKER-7731" not in caplog.text
