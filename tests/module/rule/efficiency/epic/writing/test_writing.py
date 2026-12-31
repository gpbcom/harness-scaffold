from __future__ import annotations

from asyncio import run
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind
from hscaffold.module.rule.efficiency.exception import SEEfficiencyAnalystFailedError, SEEfficiencyEpicNotDoneError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from tests.module.rule.efficiency.epic.writing.helpers import (
    PHASE_MARKER,
    PREVIOUS_LEVER,
    PREVIOUS_MARKER,
    PRIORITIES,
    a_flow,
    previous_report,
    sample_facts,
    valid_report,
)


class TestEpicReportWriting:
    def test_the_prompt_holds_its_parts_in_order_with_the_exact_text(self, tmp_path: Path) -> None:
        flow, _, _, _ = a_flow(tmp_path / "project", valid_report())
        facts = sample_facts()
        template = flow.writing.template()
        prompt = flow.prompt(facts, f"{PREVIOUS_MARKER}.", f"{PHASE_MARKER}.", template)
        expected = "\n\n".join(
            [
                "Write the efficiency report of the epic E3.2 from this template, and answer with the report only.",
                template.replace("{phase}", "E3.2"),
                "The facts of the epic, as JSON:",
                facts.model_dump_json(indent=2),
                "The report of the previous epic:",
                f"{PREVIOUS_MARKER}.",
                "Say what each lever of the previous epic changed, and cite its ID.",
                "The report of the phase before:",
                f"{PHASE_MARKER}.",
                "Write only figures found in the facts, and write not known for the rest. "
                "Give each lever an ID LV-E3.2-<nn>, with two digits, "
                f"and a priority among {', '.join(PRIORITIES)}.",
            ]
        )
        assert prompt == expected

    def test_the_prompt_leaves_out_the_previous_and_phase_parts_when_there_are_none(self, tmp_path: Path) -> None:
        flow, _, _, _ = a_flow(tmp_path / "project", valid_report())
        prompt = flow.prompt(sample_facts(), None, None, flow.writing.template())
        assert "The report of the previous epic:" not in prompt
        assert "Say what each lever of the previous epic changed, and cite its ID." not in prompt
        assert "The report of the phase before:" not in prompt
        assert "{phase}" not in prompt
        assert "# Efficiency report of E3.2" in prompt

    def test_the_prompt_holds_only_the_phase_report_when_there_is_no_previous_epic(self, tmp_path: Path) -> None:
        flow, _, _, _ = a_flow(tmp_path / "project", valid_report())
        prompt = flow.prompt(sample_facts(), None, f"{PHASE_MARKER}.", flow.writing.template())
        assert "The report of the previous epic:" not in prompt
        assert prompt.index("The report of the phase before:") < prompt.index("Write only figures found")

    @pytest.mark.parametrize(("epic", "expected"), [("E3.2", "P2"), ("E3.1", "P2"), ("E10.4", "P9"), ("E0.1", None)])
    def test_the_phase_before_an_epic_is_found(self, tmp_path: Path, epic: str, expected: str) -> None:
        flow, _, _, _ = a_flow(tmp_path / "project", valid_report())
        assert flow.phase_before(epic) == expected

    def test_a_valid_answer_is_written_and_succeeds(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, stream, _ = a_flow(root, valid_report(), previous=None)
        assert run(flow.write("E3.2")) == ExitCode.SUCCESS
        report = EfficiencyReportFile(root)
        path = report.path("E3.2")
        assert path == root / ".harness" / "efficiency" / "EFFICIENCY-E3.2.md"
        assert report.read("E3.2").strip() == valid_report().strip()
        assert f"The efficiency report of E3.2 is written: {path}" in stream.getvalue()
        assert len(tool.prompts()) == 1

    def test_the_previous_epic_report_and_the_phase_report_are_passed_when_they_exist(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        report = EfficiencyReportFile(root)
        report.write("E3.1", previous_report())
        report.write("P2", f"{PHASE_MARKER}.\n")
        flow, tool, _, _ = a_flow(root, valid_report(cites=PREVIOUS_LEVER))
        run(flow.write("E3.2"))
        prompt = tool.prompts()[0]
        assert PREVIOUS_MARKER in prompt
        assert f"{PHASE_MARKER}." in prompt

    def test_no_previous_or_phase_report_is_passed_when_none_exists(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _, _ = a_flow(root, valid_report())
        run(flow.write("E3.2"))
        prompt = tool.prompts()[0]
        assert PREVIOUS_MARKER not in prompt
        assert "The report of the previous epic:" not in prompt
        assert "The report of the phase before:" not in prompt

    def test_an_answer_that_does_not_cite_a_lever_of_the_previous_epic_is_not_written(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        EfficiencyReportFile(root).write("E3.1", previous_report())
        flow, _, stream, _ = a_flow(root, valid_report())
        assert run(flow.write("E3.2")) == ExitCode.FAILURE
        assert not EfficiencyReportFile(root).exists("E3.2")
        assert f"The lever {PREVIOUS_LEVER} of the previous epic is not followed up." in stream.getvalue()

    def test_an_answer_that_cites_a_lever_of_the_previous_epic_is_written(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        EfficiencyReportFile(root).write("E3.1", previous_report())
        flow, _, _, _ = a_flow(root, valid_report(cites=PREVIOUS_LEVER))
        assert run(flow.write("E3.2")) == ExitCode.SUCCESS
        assert EfficiencyReportFile(root).exists("E3.2")

    def test_an_answer_with_an_invented_figure_is_not_written(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, stream, _ = a_flow(root, valid_report() + "\nThe cost was 4,321 tokens.\n", previous=None)
        assert run(flow.write("E3.2")) == ExitCode.FAILURE
        assert not EfficiencyReportFile(root).exists("E3.2")
        assert "4,321" in stream.getvalue()
        assert len(tool.prompts()) == 1

    def test_a_failing_answer_leaves_a_report_already_written_unchanged(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        report = EfficiencyReportFile(root)
        report.write("E3.2", valid_report())
        before = report.path("E3.2").read_bytes()
        flow, _, _, _ = a_flow(root, valid_report() + "\nThe cost was 4,321 tokens.\n", previous=None)
        assert run(flow.write("E3.2")) == ExitCode.FAILURE
        assert report.path("E3.2").read_bytes() == before

    def test_a_failed_analyst_raises_and_writes_nothing(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _, _ = a_flow(root, None)
        with pytest.raises(SEEfficiencyAnalystFailedError):
            run(flow.write("E3.2"))
        assert tool.prompts()
        assert not EfficiencyReportFile(root).exists("E3.2")

    def test_an_epic_with_a_ticket_not_done_runs_no_agent(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _, analysed = a_flow(root, valid_report(), sample_facts(last_done=False))
        with pytest.raises(SEEfficiencyEpicNotDoneError):
            run(flow.write("E3.2"))
        assert tool.prompts() == []
        assert analysed == []
        assert not EfficiencyReportFile(root).exists("E3.2")

    def test_a_phase_report_keeps_its_bytes_after_an_epic_report_is_written(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        report = EfficiencyReportFile(root)
        report.write("P2", f"{PHASE_MARKER}.\r\nA second line.\n")
        before = report.path("P2").read_bytes()
        flow, _, _, _ = a_flow(root, valid_report(), previous=None)
        assert run(flow.write("E3.2")) == ExitCode.SUCCESS
        assert report.path("P2").read_bytes() == before

    def test_the_analyst_runs_once_through_analyse(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _, analysed = a_flow(root, valid_report(), previous=None)
        run(flow.write("E3.2"))
        assert len(analysed) == 1
        timeout_s = AgentRunRequestBuilder().timeout_for(AgentKind.EFFICIENCY_ANALYST)
        time_line = AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=timeout_s)
        assert tool.prompts() == [f"{analysed[0]}\n\n{flow.writing.ANSWER_LINE}\n\n{time_line}"]
