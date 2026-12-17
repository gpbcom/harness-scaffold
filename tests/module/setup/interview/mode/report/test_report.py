from __future__ import annotations

import io
from datetime import date
from pathlib import Path
from typing import Dict, List, Tuple

import pytest
import yaml
from pydantic import JsonValue

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.core.terminal.output.mode.mode import ModeProbe
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.question.question import InterviewQuestion
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import SEInterviewRecordMissing, SEInterviewRecordUnparsable
from hscaffold.module.setup.interview.mode.report.report import InterviewReport
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.setup.interview.sample_source import SampleQuestionSource

DAY = date(2026, 12, 3)
NOT_CONFIRMED = "The record is not confirmed: nothing is generated from it."


def question(topic_id: str) -> InterviewQuestion:
    return SampleQuestionSource().questions(topic_id)[0]


def pending_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", DAY, source.topics())


def settled_record() -> InterviewRecord:
    recorder = AnswerRecorder()
    record = recorder.type_answer(pending_record(), question("FT-01"), "Invoices", "Ana", DAY)
    record = recorder.choose(record, question("TT-01"), "python", "Ana", DAY)
    return recorder.choose(record, question("TT-02"), "github", "Ana", DAY)


def setup(tmp_path: Path, record: InterviewRecord) -> Tuple[ScopeRoots, Path]:
    project = tmp_path / "project"
    home = tmp_path / "home"
    home.mkdir(parents=True)
    path = project / InterviewRecordFile.RECORD_PATH
    InterviewRecordFile().write(path, record)
    return ScopeRoots(project=project, home=home), path


def console() -> Tuple[TerminalConsole, io.StringIO]:
    stream = io.StringIO()
    probe = ModeProbe(environment={"NO_COLOR": "1"}, stdout=stream, stdin=io.StringIO(""), non_interactive=True)
    return TerminalConsole(probe=probe), stream


def write_config(project: Path, data: Dict[str, JsonValue]) -> None:
    (project / "harness.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")


def snapshot(folder: Path) -> Dict[str, bytes]:
    return {str(item): item.read_bytes() for item in sorted(folder.rglob("*")) if item.is_file()}


class TestInterviewReport:
    def test_a_topic_with_no_answer_and_no_reason_makes_the_report_fail_and_names_the_topic(
        self, tmp_path: Path
    ) -> None:
        roots, _ = setup(tmp_path, pending_record())
        terminal, stream = console()
        assert InterviewReport(roots, terminal).report() == ExitCode.FAILURE
        assert "TT-02" in stream.getvalue()

    def test_a_settled_record_shows_its_coverage_and_succeeds(self, tmp_path: Path) -> None:
        roots, _ = setup(tmp_path, settled_record())
        terminal, stream = console()
        assert InterviewReport(roots, terminal).report() == ExitCode.SUCCESS
        output = stream.getvalue()
        assert "Interview coverage   acme-api" in output
        assert "Every topic has a state. The record can be confirmed." in output

    def test_a_record_that_is_not_confirmed_says_nothing_is_generated_from_it(self, tmp_path: Path) -> None:
        roots, _ = setup(tmp_path, settled_record())
        terminal, stream = console()
        InterviewReport(roots, terminal).report()
        assert NOT_CONFIRMED in stream.getvalue().splitlines()

    def test_the_reading_line_comes_before_the_coverage(self, tmp_path: Path) -> None:
        roots, _ = setup(tmp_path, settled_record())
        terminal, stream = console()
        InterviewReport(roots, terminal).report()
        output = stream.getvalue()
        assert InterviewReport.LOADING.format(path=InterviewRecordFile.RECORD_PATH) in output
        assert output.index("Reading") < output.index("Interview coverage")

    def test_the_report_works_without_a_terminal_and_changes_no_file(self, tmp_path: Path) -> None:
        roots, _ = setup(tmp_path, settled_record())
        write_config(roots.project, {"languages": ["python"]})
        before = snapshot(tmp_path)
        terminal, _ = console()
        assert InterviewReport(roots, terminal).report() == ExitCode.SUCCESS
        assert snapshot(tmp_path) == before

    def test_an_unparsable_record_is_refused_and_no_count_is_printed(self, tmp_path: Path) -> None:
        roots, path = setup(tmp_path, settled_record())
        path.write_text("# Interview record\n\nNo block here.\n", encoding="utf-8")
        terminal, stream = console()
        with pytest.raises(SEInterviewRecordUnparsable):
            InterviewReport(roots, terminal).report()
        assert "Topics" not in stream.getvalue()
        assert "Interview coverage" not in stream.getvalue()

    def test_a_missing_record_is_refused(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        home = tmp_path / "home"
        project.mkdir()
        home.mkdir()
        terminal, _ = console()
        with pytest.raises(SEInterviewRecordMissing):
            InterviewReport(ScopeRoots(project=project, home=home), terminal).report()

    def test_the_keys_written_are_the_answered_keys_that_harness_yaml_holds_sorted(self, tmp_path: Path) -> None:
        record = settled_record()
        roots, _ = setup(tmp_path, record)
        write_config(roots.project, {"languages": ["python"], "git": {"host": "github"}, "other": 1})
        assert InterviewReport(roots).keys_written(record) == ["git.host", "languages"]

    def test_a_key_that_harness_yaml_lacks_is_not_listed(self, tmp_path: Path) -> None:
        record = settled_record()
        roots, _ = setup(tmp_path, record)
        write_config(roots.project, {"languages": ["python"]})
        assert InterviewReport(roots).keys_written(record) == ["languages"]

    def test_no_key_is_listed_when_harness_yaml_is_missing(self, tmp_path: Path) -> None:
        record = settled_record()
        roots, _ = setup(tmp_path, record)
        keys: List[str] = InterviewReport(roots).keys_written(record)
        assert keys == []

    def test_the_keys_line_never_shows_a_value_of_harness_yaml(self, tmp_path: Path) -> None:
        roots, _ = setup(tmp_path, settled_record())
        write_config(roots.project, {"languages": ["zz-secret-value"], "git": {"host": "zz-other-value"}})
        terminal, stream = console()
        InterviewReport(roots, terminal).report()
        output = stream.getvalue()
        assert "Keys written to harness.yaml: git.host, languages" in output
        assert "zz-secret-value" not in output
        assert "zz-other-value" not in output

    def test_the_report_names_its_config_file_and_its_loading_line(self) -> None:
        assert InterviewReport.CONFIG_FILE == "harness.yaml"
        assert "{path}" in InterviewReport.LOADING
