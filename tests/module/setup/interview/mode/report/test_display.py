from __future__ import annotations

import io
from datetime import date
from pathlib import Path
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.mode.report.report import InterviewReport
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
NO_PROJECT = Path("no-such-project")
NOT_CONFIRMED = "The record is not confirmed: nothing is generated from it."


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def pending_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def partial_record() -> InterviewRecord:
    recorder = AnswerRecorder()
    record = recorder.type_answer(pending_record(), question("FT-01"), "Invoices", "Ana", DAY)
    return recorder.propose(record, question("TT-01"), "Python", "scan", "pyproject.toml", DAY)


def complete_record() -> InterviewRecord:
    recorder = AnswerRecorder()
    record = recorder.type_answer(pending_record(), question("FT-01"), "Invoices", "Ana", DAY)
    record = recorder.choose(record, question("TT-01"), "python", "Ana", DAY)
    return recorder.leave_open(record, question("TT-02"), "The host is not chosen yet", "Ana", DAY)


def confirmed_record() -> InterviewRecord:
    data = complete_record().model_dump(mode="json", by_alias=True)
    data.update({"status": "confirmed", "confirmed-by": "Ana", "confirmed-on": "2026-12-04"})
    return InterviewRecord.model_validate(data)


def a_report(project: Path = NO_PROJECT, console: Optional[TerminalConsole] = None) -> InterviewReport:
    return InterviewReport(ScopeRoots(project=project, home=project), console)


def show(record: InterviewRecord, project: Path = NO_PROJECT, columns: str = "120") -> List[str]:
    stream = io.StringIO()
    probe = ModeProbe(
        environment={"NO_COLOR": "1", "COLUMNS": columns},
        stdout=stream,
        stdin=io.StringIO(""),
        non_interactive=True,
    )
    a_report(project, TerminalConsole(probe=probe)).display(record)
    return [line.rstrip() for line in stream.getvalue().splitlines()]


def first(lines: List[str], text: str) -> int:
    for index, line in enumerate(lines):
        if text in line:
            return index
    raise AssertionError(f"No line holds {text!r} in {lines!r}.")


class TestReportDisplay:
    def test_each_topic_is_counted_once_and_the_totals_add_up(self) -> None:
        counts = a_report().counts(partial_record())
        assert counts["functional"] == {
            "topics": 1,
            "answered": 1,
            "proposed": 0,
            "open": 0,
            "not-applicable": 0,
            "to-do": 0,
        }
        assert counts["technical"] == {
            "topics": 2,
            "answered": 0,
            "proposed": 1,
            "open": 0,
            "not-applicable": 0,
            "to-do": 1,
        }
        assert counts["total"] == {
            "topics": 3,
            "answered": 1,
            "proposed": 1,
            "open": 0,
            "not-applicable": 0,
            "to-do": 1,
        }

    def test_an_open_topic_is_counted_as_open_and_not_as_to_do(self) -> None:
        counts = a_report().counts(complete_record())
        assert counts["technical"]["open"] == 1
        assert counts["total"]["to-do"] == 0
        assert counts["total"]["topics"] == 3

    def test_the_reading_line_is_written_by_report_and_not_by_display(self) -> None:
        assert not any(line.startswith("Reading") for line in show(partial_record()))

    def test_the_empty_state_tells_to_start_the_interview(self) -> None:
        lines = show(pending_record())
        assert "No question answered yet. Start with `/interview`." in lines
        assert first(lines, "To do (3)") < first(lines, "No question answered yet")

    def test_the_partial_state_lists_proposals_and_topics_to_do_in_order(self) -> None:
        lines = show(partial_record())
        assert lines[0] == "Interview coverage   acme-api   record: docs/INTERVIEW.md   status: draft"
        order = [
            first(lines, "Part"),
            first(lines, "Proposals to confirm (1)"),
            first(lines, "To do (1)"),
            first(lines, "Technical coverage of the catalogue"),
            first(lines, "To confirm: give a state to the 1 topics still to do."),
            first(lines, NOT_CONFIRMED),
        ]
        assert order == sorted(order)
        assert "TT-01.1  Which languages will the project use?  (Proposed, from pyproject.toml)" in lines
        assert "TT-02  Git host  pending" in lines
        assert "Technical coverage of the catalogue: 1 of 2 topics asked" in lines

    def test_the_complete_state_says_the_record_can_be_confirmed(self) -> None:
        lines = show(complete_record())
        assert "Every topic has a state. The record can be confirmed." in lines
        assert NOT_CONFIRMED in lines

    def test_the_confirmed_state_shows_who_confirmed_and_the_next_step(self) -> None:
        lines = show(confirmed_record())
        assert lines[0].endswith("status: confirmed on 2026-12-04 by Ana")
        assert "Next step: generate the specifications from the record, then run hscaffold init." in lines
        assert NOT_CONFIRMED not in lines

    def test_a_table_with_one_line_per_part_and_a_total_is_shown_on_a_wide_terminal(self) -> None:
        lines = show(partial_record())
        heading = lines[first(lines, "Part")]
        words = ["Part", "Topics", "Answered", "Proposed", "Open", "Not appl.", "To do"]
        positions = [heading.index(word) for word in words]
        assert positions == sorted(positions)
        assert lines[first(lines, "Functional  ")].split()[:3] == ["Functional", "1", "1"]
        assert lines[first(lines, "Technical  ")].split()[:2] == ["Technical", "2"]
        assert lines[first(lines, "Total  ")].split()[:2] == ["Total", "3"]

    def test_each_part_is_one_line_under_80_columns(self) -> None:
        lines = show(partial_record(), columns="60")
        assert "Functional: 1 topics, answered 1, proposed 0, open 0, not applicable 0, to do 0" in lines
        assert "Technical: 2 topics, answered 0, proposed 1, open 0, not applicable 0, to do 1" in lines
        assert "Total: 3 topics, answered 1, proposed 1, open 0, not applicable 0, to do 1" in lines
        assert not any("Not appl." in line for line in lines)

    def test_lists_with_nothing_in_them_are_left_out(self) -> None:
        text = "\n".join(show(complete_record()))
        assert "Proposals to confirm" not in text
        assert "To do (" not in text
        assert "Not applicable (" not in text

    def test_an_open_topic_is_shown_with_its_reason(self) -> None:
        lines = show(complete_record())
        assert "Open topics (1)" in lines
        assert "TT-02  Git host  The host is not chosen yet" in lines

    def test_not_applicable_topics_are_grouped_by_reason(self) -> None:
        recorder = AnswerRecorder()
        record = recorder.not_applicable(partial_record(), question("TT-02"), "No remote", "Ana", DAY)
        record = recorder.not_applicable(record, question("FT-01"), "No remote", "Ana", DAY)
        lines = show(record)
        assert "Not applicable (2)" in lines
        assert "FT-01, TT-02: No remote" in lines

    def test_the_keys_line_names_the_keys(self, tmp_path: Path) -> None:
        (tmp_path / "harness.yaml").write_text("languages:\n- python\ngit:\n  host: github\n", encoding="utf-8")
        record = AnswerRecorder().choose(complete_record(), question("TT-02"), "github", "Ana", DAY)
        lines = show(record, tmp_path)
        assert "Keys written to harness.yaml: git.host, languages" in lines

    def test_the_keys_line_says_none_when_nothing_was_written(self) -> None:
        assert "Keys written to harness.yaml: none" in show(complete_record())

    @pytest.mark.parametrize("columns", ["120", "60"])
    def test_plain_output_holds_no_escape_sequence(self, columns: str) -> None:
        assert not any("\x1b" in line for line in show(partial_record(), columns=columns))

    def test_display_never_changes_the_record_it_shows(self) -> None:
        record = partial_record()
        before: Dict[str, JsonValue] = dict(record.model_dump(mode="json"))
        show(record)
        assert record.model_dump(mode="json") == before
        assert record.status == RecordStatus.DRAFT
