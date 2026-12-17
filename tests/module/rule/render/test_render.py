from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.extension.adapter.ai.codex.rule.layout import CodexRuleLayout
from hscaffold.extension.adapter.ai.layout import RuleLayout
from hscaffold.model.core.config.ai.tool.enums import AiToolScope
from hscaffold.model.core.config.harness.config.config import HarnessConfig
from hscaffold.module.rule.render.render import RuleRender
from hscaffold.module.rule.render.source.source import RuleSource
from tests.module.rule.render.limited_layout import LimitedRuleLayout
from tests.module.rule.render.stand_in_layout import StandInRuleLayout


class TestRuleRender:
    LINES: List[Tuple[str, str]] = [
        ("K1", "- **K1** " + "x" * 120),
        ("K2", "- **K2** " + "x" * 120),
        ("K3", "- **K3** " + "x" * 120),
        ("K4", "- **K4** " + "x" * 120),
    ]

    @staticmethod
    def config(tools: Optional[List[str]] = None, languages: Optional[List[str]] = None) -> HarnessConfig:
        language_values: List[JsonValue] = [*(languages or ["typescript"])]
        data: Dict[str, JsonValue] = {
            "project": {"name": "demo"},
            "languages": language_values,
            "git": {"host": "github"},
            "project-management": {"tool": "none"},
            "ai-tools": [{"id": tool, "scope": "project"} for tool in (tools or ["claude-code"])],
        }
        return HarnessConfigFile().validate(yaml.safe_load(yaml.safe_dump(data)))

    @staticmethod
    def render(layouts: List[RuleLayout]) -> RuleRender:
        return RuleRender(layouts=layouts)

    def test_a_chosen_tool_gets_one_rendering_with_its_path_and_the_block(self, tmp_path: Path) -> None:
        config = self.config()
        render = self.render([StandInRuleLayout()])
        lines = RuleSource().lines(config, tmp_path)

        renderings = render.renderings(config, "claude-code", AiToolScope.PROJECT, tmp_path, {})

        assert len(renderings) == 1
        rendering = renderings[0]
        assert (rendering.tool, rendering.path, rendering.cut, rendering.bytes_max) == (
            "claude-code",
            "RULES.md",
            [],
            None,
        )
        assert rendering.text == render._block([line for _, line in lines], [], StandInRuleLayout())
        assert rendering.text.startswith(f"{RuleLayout.START_MARKER}\n{RuleRender.HEADING}\n\n")
        assert rendering.text.endswith(f"{RuleLayout.END_MARKER}\n")

    def test_a_tool_not_in_the_config_gets_nothing(self, tmp_path: Path) -> None:
        render = self.render([StandInRuleLayout(), CodexRuleLayout()])

        assert render.renderings(self.config(["claude-code"]), "codex", AiToolScope.PROJECT, tmp_path, {}) == []

    def test_the_global_scope_gets_nothing(self, tmp_path: Path) -> None:
        render = self.render([StandInRuleLayout()])

        assert render.renderings(self.config(), "claude-code", AiToolScope.GLOBAL, tmp_path, {}) == []

    def test_a_tool_without_a_layout_gets_nothing_and_a_warning_names_it(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        render = self.render([StandInRuleLayout()])
        config = self.config(["claude-code", "codex"])

        with caplog.at_level(logging.WARNING):
            result = render.renderings(config, "codex", AiToolScope.PROJECT, tmp_path, {})

        assert result == []
        warnings = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert any("codex" in record.getMessage() for record in warnings)

    def test_the_layout_of_a_tool_is_found_by_its_id(self) -> None:
        layout = CodexRuleLayout()

        assert self.render([StandInRuleLayout(), layout]).layout("codex") is layout

    def test_an_unknown_tool_has_no_layout_and_is_named_in_a_warning(self, caplog: pytest.LogCaptureFixture) -> None:
        with caplog.at_level(logging.WARNING):
            found = self.render([StandInRuleLayout()]).layout("antigravity")

        assert found is None
        assert any("antigravity" in record.getMessage() for record in caplog.records)

    def test_the_path_of_another_chosen_tool_present_in_the_texts_also_gets_the_block(self, tmp_path: Path) -> None:
        config = self.config(["claude-code", "codex"])
        render = self.render([StandInRuleLayout(), CodexRuleLayout()])
        texts = {"AGENTS.md": "# Mine\n", "OTHER.md": "unrelated\n"}

        renderings = render.renderings(config, "claude-code", AiToolScope.PROJECT, tmp_path, texts)

        assert [item.path for item in renderings] == ["AGENTS.md", "RULES.md"]
        assert renderings[0].tool == "codex"
        assert renderings[0].text.startswith("# Mine\n\n" + RuleLayout.START_MARKER)
        assert renderings[1].text.startswith(RuleLayout.START_MARKER)

    def test_the_path_of_a_tool_the_config_does_not_choose_is_left_alone(self, tmp_path: Path) -> None:
        render = self.render([StandInRuleLayout(), CodexRuleLayout()])

        renderings = render.renderings(
            self.config(), "claude-code", AiToolScope.PROJECT, tmp_path, {"AGENTS.md": "x\n"}
        )

        assert [item.path for item in renderings] == ["RULES.md"]

    def test_a_block_with_no_line_holds_the_empty_line(self) -> None:
        block = self.render([StandInRuleLayout()])._block([], [], StandInRuleLayout())

        assert block == (
            f"{RuleLayout.START_MARKER}\n{RuleRender.HEADING}\n\n{RuleRender.EMPTY_LINE}\n{RuleLayout.END_MARKER}\n"
        )

    def test_a_block_with_cut_rules_ends_with_a_note_naming_them(self) -> None:
        block = self.render([LimitedRuleLayout()])._block(["- **K1** a"], ["K2", "K3"], LimitedRuleLayout())

        assert block == (
            f"{RuleLayout.START_MARKER}\n{RuleRender.HEADING}\n\n- **K1** a\n\n"
            "> Shortened to fit the limit of 440 bytes of claude-code: 2 rules left out: K2, K3.\n"
            f"{RuleLayout.END_MARKER}\n"
        )

    def test_a_text_that_fits_is_left_whole(self) -> None:
        rendering = self.render([LimitedRuleLayout()]).rendering(LimitedRuleLayout(), self.LINES[:2], None)

        assert rendering.cut == []
        assert rendering.bytes_max == 440
        assert "Shortened" not in rendering.text
        assert "- **K2**" in rendering.text

    def test_a_text_over_the_limit_is_cut_from_the_end_and_a_warning_names_each_cut_key(
        self, caplog: pytest.LogCaptureFixture
    ) -> None:
        render = self.render([LimitedRuleLayout()])

        with caplog.at_level(logging.WARNING):
            rendering = render.rendering(LimitedRuleLayout(), self.LINES, None)

        assert len(rendering.text.encode("utf-8")) <= 440
        assert rendering.cut == ["K3", "K4"]
        assert "- **K1**" in rendering.text
        assert "- **K2**" in rendering.text
        assert "- **K3**" not in rendering.text
        assert "2 rules left out: K3, K4." in rendering.text
        assert "limit of 440 bytes of claude-code" in rendering.text
        warnings = " ".join(r.getMessage() for r in caplog.records if r.levelno == logging.WARNING)
        assert "K3" in warnings
        assert "K4" in warnings
        assert "claude-code" in warnings

    def test_three_lines_of_which_two_fit_cut_the_last_one(self) -> None:
        rendering = self.render([LimitedRuleLayout()]).rendering(LimitedRuleLayout(), self.LINES[:3], None)

        assert rendering.cut == ["K3"]
        assert len(rendering.text.encode("utf-8")) <= 440
        assert "1 rules left out: K3." in rendering.text

    def test_an_existing_text_is_kept_around_the_block(self) -> None:
        rendering = self.render([StandInRuleLayout()]).rendering(StandInRuleLayout(), self.LINES[:1], "# Mine\n")

        assert rendering.text.startswith("# Mine\n\n" + RuleLayout.START_MARKER)
        assert rendering.cut == []

    def test_a_layout_offered_by_an_adapter_is_used_when_none_was_injected(self, tmp_path: Path) -> None:
        config = self.config()

        renderings = RuleRender().renderings(
            config, "claude-code", AiToolScope.PROJECT, tmp_path, {}, [StandInRuleLayout()]
        )

        assert [item.path for item in renderings] == ["RULES.md"]

    def test_no_layout_is_known_when_none_was_injected_nor_offered(self, tmp_path: Path) -> None:
        assert RuleRender().renderings(self.config(), "claude-code", AiToolScope.PROJECT, tmp_path, {}) == []
