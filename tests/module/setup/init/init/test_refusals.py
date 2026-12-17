from __future__ import annotations

import asyncio
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.setup.exception import SESetupFolderHoldsProjectError
from hscaffold.module.setup.init.flow import InitFlow
from hscaffold.module.setup.wizard.wizard import SetupWizard
from tests.module.setup.init.init.conftest import FlowBuilder, InterruptedInput, Snapshot


class TestInitFlowRefusals:
    def test_a_no_writes_nothing_and_says_so(self, build: FlowBuilder, snapshot: Snapshot) -> None:
        flow, probe, folder = build(["n"])
        before = snapshot(folder)
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        assert "Nothing was written." in probe.output.getvalue()
        assert "Generating" not in probe.output.getvalue()
        assert snapshot(folder) == before

    def test_a_folder_that_did_not_exist_does_not_exist_after_a_no(self, build: FlowBuilder, tmp_path: Path) -> None:
        target = tmp_path / "new" / "deeper" / "project"
        flow, _, _ = build(["n"], project=target)
        assert asyncio.run(flow.init()) == ExitCode.SUCCESS
        assert not target.exists()
        assert not (tmp_path / "new").exists()

    def test_ctrl_c_at_the_summary_is_cancelled_and_writes_nothing(
        self, build: FlowBuilder, snapshot: Snapshot
    ) -> None:
        flow, probe, folder = build(interrupt=True)
        before = snapshot(folder)
        assert asyncio.run(flow.init()) == ExitCode.CANCELLED
        assert InitFlow.CANCELLED_LINE == "Setup cancelled. Nothing was written."
        assert InitFlow.CANCELLED_LINE in probe.output.getvalue()
        assert snapshot(folder) == before

    def test_ctrl_c_at_the_summary_removes_the_folders_it_created(self, build: FlowBuilder, tmp_path: Path) -> None:
        target = tmp_path / "new" / "project"
        flow, _, _ = build(interrupt=True, project=target)
        assert asyncio.run(flow.init()) == ExitCode.CANCELLED
        assert not (tmp_path / "new").exists()

    def test_a_wizard_result_other_than_success_is_returned_unchanged(self, build: FlowBuilder) -> None:
        flow, probe, folder = build()
        probe.stdin = InterruptedInput("")
        assert asyncio.run(flow.init()) == ExitCode.CANCELLED
        assert probe.output.getvalue().count(SetupWizard.CANCELLED_LINE) == 1
        assert list(folder.iterdir()) == []

    def test_a_folder_holding_a_project_is_refused_by_the_wizard(self, build: FlowBuilder) -> None:
        flow, _, folder = build(["y"])
        (folder / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
        with pytest.raises(SESetupFolderHoldsProjectError):
            asyncio.run(flow.init())
        assert not (folder / "harness.yaml").exists()
