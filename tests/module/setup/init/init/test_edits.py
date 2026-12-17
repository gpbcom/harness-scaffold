from __future__ import annotations

import asyncio
from typing import Type

import pytest

from hscaffold.core.config.file import HarnessConfigFile
from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.extension.adapter.ai.availability.availability import ToolAvailability
from hscaffold.model.module.setup.summary.enums import SummaryStep
from hscaffold.module.setup.wizard.step.ai.tool import AiToolStep
from hscaffold.module.setup.wizard.step.host.host import GitHostStep
from hscaffold.module.setup.wizard.step.language.language import LanguageStep
from hscaffold.module.setup.wizard.step.management.management import ManagementToolStep
from hscaffold.module.setup.wizard.step.module.module import ModuleStep
from hscaffold.module.setup.wizard.step.project.project import ProjectStep
from hscaffold.module.setup.wizard.step.step import WizardStep
from tests.module.setup.init.init.conftest import FlowBuilder


class TestInitFlowEdits:
    def test_an_edit_asks_the_step_again_and_shows_the_summary_again_before_a_yes(self, build: FlowBuilder) -> None:
        flow, probe, folder = build(["e", "project", "renamed", "", "y"])
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        assert text.count("Write these files?") == 2
        assert text.count("Step 1 of 5") == 4
        assert text.index("Write these files?") < text.rindex("Step 1 of 5") < text.rindex("Write these files?")
        assert HarnessConfigFile().load(folder / "harness.yaml").project.name == "renamed"

    def test_an_edit_followed_by_a_no_writes_nothing(self, build: FlowBuilder) -> None:
        flow, probe, folder = build(["e", "project", "renamed", "", "n"])
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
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

    def test_the_ai_tools_step_of_an_edit_reads_what_the_wizard_probed(self, build: FlowBuilder) -> None:
        flow, _, _ = build()
        flow.wizard.availability = {"codex": ToolAvailability(installed=True, version="1.2.3")}
        step = flow.step(SummaryStep.AI_TOOLS)
        assert isinstance(step, AiToolStep)
        assert step.availability == flow.wizard.availability
