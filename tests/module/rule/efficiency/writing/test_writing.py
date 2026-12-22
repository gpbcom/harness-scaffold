from __future__ import annotations

from asyncio import run
from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.rule.efficiency.exception import SEEfficiencyAnalystFailedError, SEEfficiencyPhaseNotDoneError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from tests.module.rule.efficiency.writing.helpers import (
    PREVIOUS_MARKER,
    PRIORITIES,
    a_flow,
    sample_facts,
    valid_report,
)


class TestEfficiencyReportWriting:
    def test_the_template_holds_the_eight_headings_in_order(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        headings = [line for line in flow.template().splitlines() if line.startswith("## ")]
        assert headings == [f"## {text}" for text in EfficiencyReportFile.HEADINGS.values()]

    def test_the_template_holds_the_title_and_a_status_callout(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        lines = flow.template().splitlines()
        assert lines[0] == "# Efficiency report of {phase}"
        assert any(line.startswith("> ") for line in lines)

    @pytest.mark.parametrize("placeholder", ["{{", "}}", "TODO", "TBD", "FIXME"])
    def test_the_template_holds_no_placeholder(self, tmp_path: Path, placeholder: str) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        assert placeholder not in flow.template()

    def test_the_prompt_holds_the_template_with_the_phase_and_the_facts_json(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        facts = sample_facts()
        prompt = flow.prompt(facts, None, flow.template())
        assert "# Efficiency report of P3" in prompt
        assert "{phase}" not in prompt
        assert facts.model_dump_json(indent=2) in prompt

    def test_the_prompt_holds_the_previous_report_when_one_is_given(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        prompt = flow.prompt(sample_facts(), f"{PREVIOUS_MARKER} of P2.", flow.template())
        assert f"{PREVIOUS_MARKER} of P2." in prompt

    def test_the_prompt_holds_no_previous_report_when_none_is_given(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        assert PREVIOUS_MARKER not in flow.prompt(sample_facts(), None, flow.template())

    def test_the_prompt_asks_for_known_figures_lever_ids_and_priorities(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        prompt = flow.prompt(sample_facts(), None, flow.template())
        assert "not known" in prompt
        assert "LV-P3-" in prompt
        assert all(priority in prompt for priority in PRIORITIES)

    def test_a_valid_answer_is_written_and_succeeds(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, stream = a_flow(root, valid_report())
        assert run(flow.write("P3")) == ExitCode.SUCCESS
        report = EfficiencyReportFile(root)
        assert report.path("P3").name == "EFFICIENCY-P3.md"
        assert report.read("P3").strip() == valid_report().strip()
        assert str(report.path("P3")) in stream.getvalue()
        assert len(tool.prompts()) == 1

    def test_an_answer_with_a_figure_not_in_the_facts_leaves_no_report(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        answer = valid_report() + "\nThe cost was 4,321 tokens.\n"
        flow, tool, stream = a_flow(root, answer)
        assert run(flow.write("P3")) == ExitCode.FAILURE
        assert not EfficiencyReportFile(root).exists("P3")
        assert "4,321" in stream.getvalue()
        assert len(tool.prompts()) == 1

    def test_a_phase_with_a_ticket_not_done_runs_no_agent(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _ = a_flow(root, valid_report(), sample_facts(last_done=False))
        with pytest.raises(SEEfficiencyPhaseNotDoneError):
            run(flow.write("P3"))
        assert tool.prompts() == []
        assert not EfficiencyReportFile(root).exists("P3")

    def test_a_failed_analyst_raises_and_writes_nothing(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _ = a_flow(root, None)
        with pytest.raises(SEEfficiencyAnalystFailedError):
            run(flow.write("P3"))
        assert len(tool.prompts()) == 1
        assert not EfficiencyReportFile(root).exists("P3")

    @pytest.mark.parametrize("answer", ["", "   \n"])
    def test_an_empty_answer_raises_and_writes_nothing(self, tmp_path: Path, answer: str) -> None:
        root = tmp_path / "project"
        flow, _, _ = a_flow(root, answer)
        with pytest.raises(SEEfficiencyAnalystFailedError):
            run(flow.write("P3"))
        assert not EfficiencyReportFile(root).exists("P3")

    def test_the_previous_phase_report_is_passed_when_it_exists(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        EfficiencyReportFile(root).write("P2", f"{PREVIOUS_MARKER} of P2.\n")
        flow, tool, _ = a_flow(root, valid_report())
        run(flow.write("P3"))
        assert f"{PREVIOUS_MARKER} of P2." in tool.prompts()[0]

    def test_no_previous_report_is_passed_when_the_previous_phase_has_none(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _ = a_flow(root, valid_report())
        run(flow.write("P3"))
        assert PREVIOUS_MARKER not in tool.prompts()[0]

    def test_a_failing_answer_leaves_a_valid_report_already_written_unchanged(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        report = EfficiencyReportFile(root)
        report.write("P3", valid_report())
        before = report.path("P3").read_bytes()
        flow, _, _ = a_flow(root, valid_report() + "\nThe cost was 4,321 tokens.\n")
        assert run(flow.write("P3")) == ExitCode.FAILURE
        assert report.path("P3").read_bytes() == before
