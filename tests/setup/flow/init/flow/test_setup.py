from __future__ import annotations

import asyncio
from pathlib import Path

from hscaffold.config.harness_config_file import HarnessConfigFile
from hscaffold.exception.enums import ExitCode
from tests.setup.flow.init.flow.conftest import FlowBuilder


class TestInitFlowSetup:
    def test_a_yes_shows_the_five_screens_in_order(self, build: FlowBuilder) -> None:
        flow, probe, _ = build(["y"])
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        text = probe.output.getvalue()
        marks = ["Harness-Scaffold project setup", "Step 1 of 5", "Write these files?", "Generating", "Setup finished"]
        positions = [text.index(mark) for mark in marks]
        assert positions == sorted(positions)

    def test_a_yes_leaves_no_setup_state_behind(self, build: FlowBuilder) -> None:
        flow, _, folder = build(["y"])
        asyncio.run(flow.init())
        assert (folder / "harness.yaml").is_file()
        assert not (folder / ".hscaffold" / "setup.json").exists()

    def test_the_saved_harness_yaml_holds_the_answers(self, build: FlowBuilder) -> None:
        flow, _, folder = build(["y"])
        asyncio.run(flow.init())
        config = HarnessConfigFile().load(folder / "harness.yaml")
        assert config.project.name == folder.name
        assert [language.id for language in config.languages] == ["python"]
        assert config.git.host.value == "plain"
        assert config.project_management.tool.value == "none"
        assert [(tool.id.value, tool.scope.value) for tool in config.ai_tools] == [("claude-code", "project")]

    def test_a_folder_that_did_not_exist_is_created_by_a_yes(self, build: FlowBuilder, tmp_path: Path) -> None:
        target = tmp_path / "new" / "project"
        flow, _, _ = build(["y"], project=target)
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        assert (target / "harness.yaml").is_file()
