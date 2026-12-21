from __future__ import annotations

# Standard library imports
import asyncio
from pathlib import Path
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.model.module.spec.mockup.mockup import Mockup
from hscaffold.model.module.spec.mockup.state.state import ScreenState
from hscaffold.module.spec.mockup.exception import SESpecMockupAgentFailed
from hscaffold.module.spec.mockup.generation.generation import MockupGeneration
from tests.contract.ai.fake.tool import FakeAiToolAdapter
from tests.module.spec.mockup.generation.stand_in_tool import StandInMockupTool


class TestMockupGeneration:
    HTML = "<!DOCTYPE html><html><body><table></table></body></html>"

    def _config(self) -> HarnessConfig:
        return HarnessConfigFile().validate(
            {
                "project": {"name": "demo"},
                "languages": ["python"],
                "git": {"host": "github"},
                "project-management": {"tool": "none"},
                "ai-tools": [],
            }
        )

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
        return MockupGeneration(root).brief(self._mockup(persona), self._state(), sources, "English")

    def test_the_adapter_given_is_the_tool(self, tmp_path: Path) -> None:
        adapter = FakeAiToolAdapter()
        assert MockupGeneration(tmp_path, adapter=adapter).tool_for(self._config()) is adapter

    def test_without_an_ai_tool_there_is_no_tool(self, tmp_path: Path) -> None:
        assert MockupGeneration(tmp_path).tool_for(self._config()) is None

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

    def test_generate_returns_the_html_of_the_agent(self, tmp_path: Path) -> None:
        generation = MockupGeneration(tmp_path)
        html = asyncio.run(generation.generate(StandInMockupTool(self.HTML), self._mockup(), "Draw it."))
        assert html == self.HTML

    def test_a_failing_agent_is_refused(self, tmp_path: Path) -> None:
        generation = MockupGeneration(tmp_path)
        with pytest.raises(SESpecMockupAgentFailed):
            asyncio.run(generation.generate(StandInMockupTool("", fail=True), self._mockup(), "Draw it."))

    def test_an_answer_with_no_html_is_refused(self, tmp_path: Path) -> None:
        generation = MockupGeneration(tmp_path)
        with pytest.raises(SESpecMockupAgentFailed):
            asyncio.run(generation.generate(StandInMockupTool(""), self._mockup(), "Draw it."))
