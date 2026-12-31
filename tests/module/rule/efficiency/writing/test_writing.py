from __future__ import annotations

import logging
import subprocess
from asyncio import run
from pathlib import Path
from typing import Optional

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.engine.orchestrator.run.agent.request import AgentRunRequestBuilder
from hscaffold.model.engine.orchestrator.run.journal.call.enums import CallStatus
from hscaffold.model.extension.adapter.ai.run.enums import AgentKind, AgentTier, AgentTool
from hscaffold.module.rule.efficiency.exception import SEEfficiencyAnalystFailedError, SEEfficiencyPhaseNotDoneError
from hscaffold.module.rule.efficiency.report.report import EfficiencyReportFile
from hscaffold.module.rule.efficiency.writing.writing import EfficiencyReportWriting
from hscaffold.module.rule.exception import SERuleConfigRefusedError
from hscaffold.module.ticket.exception import SETicketToolMissing
from tests.module.rule.efficiency.writing.helpers import (
    PREVIOUS_MARKER,
    PRIORITIES,
    a_checkout,
    a_flow,
    a_harness,
    a_journal,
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

    def test_the_prompt_no_longer_asks_for_the_report_only(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        prompt = flow.prompt(sample_facts(), None, flow.template())
        assert prompt.startswith("Write the efficiency report of P3 from this template.\n\n")
        assert "answer with the report only" not in prompt

    def test_the_answer_line_asks_for_one_json_object_with_the_report_key(self) -> None:
        assert "JSON object" in EfficiencyReportWriting.ANSWER_LINE
        assert "report" in EfficiencyReportWriting.ANSWER_LINE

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

    def test_the_analyst_returns_the_report_of_its_answer(self, tmp_path: Path) -> None:
        flow, _, _ = a_flow(tmp_path / "project", valid_report())
        assert run(flow.analyse("Write it.")) == valid_report().strip()

    def test_the_brief_is_the_prompt_followed_by_the_answer_line(self, tmp_path: Path) -> None:
        flow, tool, _ = a_flow(tmp_path / "project", valid_report())
        run(flow.analyse("Write it."))
        timeout_s = AgentRunRequestBuilder().timeout_for(AgentKind.EFFICIENCY_ANALYST)
        limit = AgentRunRequestBuilder.TIME_LIMIT_LINE.format(timeout_s=timeout_s)
        assert tool.prompts() == [f"Write it.\n\n{flow.ANSWER_LINE}\n\n{limit}"]

    def test_the_analyst_runs_as_its_kind_with_the_catalogue_tier_and_read_only_tools(self, tmp_path: Path) -> None:
        flow, tool, _ = a_flow(tmp_path / "project", valid_report())
        run(flow.write("P3"))
        (request,) = tool.requests
        assert request.agent_kind == AgentKind.EFFICIENCY_ANALYST
        assert request.task_id == EfficiencyReportWriting.TASK_ID
        assert request.tier == AgentTier.STRONG
        assert request.tools == [AgentTool.READ, AgentTool.SEARCH]

    def test_in_a_git_checkout_the_analyst_works_in_a_throwaway_folder_removed_afterwards(self, tmp_path: Path) -> None:
        root = (tmp_path / "project").resolve()
        a_checkout(root)
        flow, tool, _ = a_flow(root, valid_report())
        assert run(flow.write("P3")) == ExitCode.SUCCESS
        (folder,) = tool.folders()
        assert not folder.resolve().is_relative_to(root)
        assert not folder.exists()
        listed = subprocess.run(
            ["git", "worktree", "list", "--porcelain"], cwd=root, check=True, capture_output=True, text=True
        ).stdout
        assert listed.count("worktree ") == 1

    def test_an_analyst_that_writes_in_its_throwaway_folder_gives_no_report(self, tmp_path: Path) -> None:
        root = (tmp_path / "project").resolve()
        a_checkout(root)
        flow, tool, _ = a_flow(root, valid_report(), writes=True)
        with pytest.raises(SEEfficiencyAnalystFailedError) as caught:
            run(flow.write("P3"))
        assert caught.value.cause == "The efficiency analyst gave no report."
        assert not (root / tool.WRITTEN_FILE).exists()
        assert not EfficiencyReportFile(root).exists("P3")

    def test_an_answer_with_a_figure_not_in_the_facts_leaves_no_report(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        answer = valid_report() + "\nThe cost was 4,321 tokens.\n"
        flow, tool, stream = a_flow(root, answer)
        assert run(flow.write("P3")) == ExitCode.FAILURE
        assert not EfficiencyReportFile(root).exists("P3")
        found = flow.checker.findings(answer.strip(), sample_facts())
        assert found
        for item in found:
            where = EfficiencyReportFile.HEADINGS[item.section] if item.section is not None else "Report"
            assert f"{where} line {item.line}: {item.message}" in stream.getvalue()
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
        with pytest.raises(SEEfficiencyAnalystFailedError) as caught:
            run(flow.write("P3"))
        assert caught.value.cause.startswith("The efficiency analyst could not run:")
        assert caught.value.action == "Check the AI tool, then write the report again."
        assert tool.prompts()
        assert not EfficiencyReportFile(root).exists("P3")

    @pytest.mark.parametrize(
        ("answer", "raw"),
        [
            ("", None),
            ("   \n", None),
            (None, '{"status": "done"}'),
            (None, '{"status": "failed"}'),
            (None, '{"status": "blocked"}'),
            (None, "A report in plain text."),
        ],
        ids=["empty-report", "blank-report", "no-report", "failed", "blocked", "no-json"],
    )
    def test_an_analyst_that_gives_no_report_raises_and_writes_nothing(
        self, tmp_path: Path, answer: Optional[str], raw: Optional[str]
    ) -> None:
        root = tmp_path / "project"
        flow, _, _ = a_flow(root, answer, raw=raw)
        with pytest.raises(SEEfficiencyAnalystFailedError) as caught:
            run(flow.write("P3"))
        assert caught.value.cause == "The efficiency analyst gave no report."
        assert caught.value.action == "Write the report again."
        assert not EfficiencyReportFile(root).exists("P3")

    def test_a_configuration_with_no_ai_tool_is_refused(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        a_harness(root, tools=[])
        flow, tool, _ = a_flow(root, valid_report())
        with pytest.raises(SETicketToolMissing) as caught:
            run(flow.write("P3"))
        assert caught.value.cause == "The configuration lists no AI tool."
        assert tool.prompts() == []

    def test_a_project_without_its_configuration_is_refused(self, tmp_path: Path) -> None:
        root = tmp_path / "project"
        flow, tool, _ = a_flow(root, valid_report())
        (root / "harness.yaml").unlink()
        with pytest.raises(SERuleConfigRefusedError):
            run(flow.write("P3"))
        assert tool.prompts() == []

    @pytest.mark.parametrize(
        ("answer", "status"), [("done", CallStatus.DONE), (None, CallStatus.FAILED)], ids=["done", "failed"]
    )
    def test_one_journal_line_names_the_analyst_and_its_task(
        self, tmp_path: Path, answer: Optional[str], status: CallStatus
    ) -> None:
        root = tmp_path / "project"
        flow, _, _ = a_flow(root, valid_report() if answer else None)
        if answer:
            run(flow.write("P3"))
        else:
            with pytest.raises(SEEfficiencyAnalystFailedError):
                run(flow.write("P3"))
        (record,) = a_journal(root).read()
        assert record.kind == AgentKind.EFFICIENCY_ANALYST
        assert record.task == "efficiency"
        assert record.status == status

    def test_no_prompt_or_report_text_is_logged(self, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
        caplog.set_level(logging.DEBUG)
        root = tmp_path / "project"
        EfficiencyReportFile(root).write("P2", f"{PREVIOUS_MARKER} of P2.\n")
        flow, _, _ = a_flow(root, valid_report())
        assert run(flow.write("P3")) == ExitCode.SUCCESS
        for text in (PREVIOUS_MARKER, "Event 0 of T3.01.", "Tickets --> Levers", flow.ANSWER_LINE):
            assert text not in caplog.text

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
