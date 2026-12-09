from __future__ import annotations

from typing import Type

import pytest

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exceptions.enums import ExitCode
from hscaffold.models.setup.summaries.enums import SummaryStep
from hscaffold.modules.setup.ai_tools.ai_tool_step import AiToolStep
from hscaffold.modules.setup.git_hosts.git_host_step import GitHostStep
from hscaffold.modules.setup.languages.language_step import LanguageStep
from hscaffold.modules.setup.management_tools.management_tool_step import ManagementToolStep
from hscaffold.modules.setup.modules.module_step import ModuleStep
from hscaffold.modules.setup.projects.project_step import ProjectStep
from hscaffold.modules.setup.steps.step import WizardStep
from tests.setup.init_flows.init_flow.conftest import FlowBuilder


class TestInitFlowEdits:
    def test_an_edit_asks_the_step_again_and_shows_the_summary_again_before_a_yes(self, build: FlowBuilder) -> None:
        flow, probe, folder = build(["e", "project", "renamed", "", "y"])
        assert flow.init() == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert text.count("Write these files?") == 2
        assert text.count("Step 1 of 5") == 4
        assert text.index("Write these files?") < text.rindex("Step 1 of 5") < text.rindex("Write these files?")
        assert HarnessConfigFile().load(folder / "harness.yaml").project.name == "renamed"

    def test_an_edit_followed_by_a_no_writes_nothing(self, build: FlowBuilder) -> None:
        flow, probe, folder = build(["e", "project", "renamed", "", "n"])
        assert flow.init() == ExitCode.SUCCESS
        assert "Nothing was written." in probe.output.getvalue()
        assert list(folder.iterdir()) == []

    @pytest.mark.parametrize(
        ("choice", "expected"),
        [
            (SummaryStep.PROJECT, ProjectStep),
            (SummaryStep.LANGUAGES, LanguageStep),
            (SummaryStep.GIT, GitHostStep),
            (SummaryStep.PROJECT_MANAGEMENT, ManagementToolStep),
            (SummaryStep.AI_TOOLS, AiToolStep),
            (SummaryStep.MODULES, ModuleStep),
        ],
    )
    def test_step_gives_the_step_class_of_each_summary_step(
        self, build: FlowBuilder, choice: SummaryStep, expected: Type[WizardStep]
    ) -> None:
        flow, _, _ = build()
        assert type(flow.step(choice)) is expected
