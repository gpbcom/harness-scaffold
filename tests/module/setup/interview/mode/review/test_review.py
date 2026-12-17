from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Callable, List, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.terminal.exception import SETerminalNonInteractiveError
from hscaffold.core.terminal.output.console.console import TerminalConsole
from hscaffold.model.module.lifecycle.root.roots import ScopeRoots
from hscaffold.model.module.setup.interview.record.enums import RecordStatus
from hscaffold.model.module.setup.interview.record.record import InterviewRecord
from hscaffold.module.setup.interview.answer.recorder import AnswerRecorder
from hscaffold.module.setup.interview.exception import SEInterviewConfirmerMissing, SEInterviewRecordUnsettled
from hscaffold.module.setup.interview.mode.review.review import InterviewReview
from hscaffold.module.setup.interview.record.record import InterviewRecordFile
from tests.module.lifecycle.tty import TtyProbe
from tests.module.setup.interview.sample_source import SampleQuestionSource

STARTED = date(2026, 12, 1)
DAY = date(2026, 12, 3)
TODAY = date(2026, 12, 8)

Reviewer = Callable[..., Tuple[InterviewReview, TtyProbe]]


def pending_record() -> InterviewRecord:
    source = SampleQuestionSource()
    return AnswerRecorder().begin("acme-api", source.catalogue_version(), "claude-code", STARTED, source.topics())


def settled_record(git_host: str = "github") -> InterviewRecord:
    source = SampleQuestionSource()
    recorder = AnswerRecorder()
    record = recorder.type_answer(pending_record(), source.questions("FT-01")[0], "A billing API.", "Ana", DAY)
    record = recorder.choose(record, source.questions("TT-01")[0], "python", "Ana", DAY)
    return recorder.choose(record, source.questions("TT-02")[0], git_host, "Ana", DAY)


def proposed_record() -> InterviewRecord:
    source = SampleQuestionSource()
    recorder = AnswerRecorder()
    record = recorder.type_answer(pending_record(), source.questions("FT-01")[0], "A billing API.", "Ana", DAY)
    record = recorder.choose(record, source.questions("TT-01")[0], "python", "Ana", DAY)
    return recorder.propose(record, source.questions("TT-02")[0], "GitHub", "scan", ".github/workflows", DAY)


@pytest.fixture
def roots(tmp_path: Path) -> ScopeRoots:
    project = tmp_path / "project"
    (project / "docs").mkdir(parents=True)
    home = tmp_path / "home"
    home.mkdir()
    return ScopeRoots(project=project, home=home)


@pytest.fixture
def record_path(roots: ScopeRoots) -> Path:
    return roots.project / InterviewRecordFile.RECORD_PATH


@pytest.fixture
def reviewer(roots: ScopeRoots) -> Reviewer:
    def _build(answers: List[str], interactive: bool = True) -> Tuple[InterviewReview, TtyProbe]:
        probe = TtyProbe("".join(f"{line}\n" for line in answers), interactive=interactive)
        return InterviewReview(roots, today=TODAY, console=TerminalConsole(probe=probe)), probe

    return _build


def stored(path: Path) -> InterviewRecord:
    return InterviewRecordFile().read(path)


class TestInterviewReview:
    def test_confirm_sets_the_status_the_name_and_the_date(self, roots: ScopeRoots) -> None:
        confirmed = InterviewReview(roots).confirm(settled_record(), "  Ana  ", TODAY)
        assert confirmed.status == RecordStatus.CONFIRMED
        assert confirmed.confirmed_by == "Ana"
        assert confirmed.confirmed_on == TODAY

    def test_confirm_refuses_a_record_with_an_unsettled_topic(self, roots: ScopeRoots) -> None:
        with pytest.raises(SEInterviewRecordUnsettled):
            InterviewReview(roots).confirm(pending_record(), "Ana", TODAY)

    def test_confirm_refuses_a_record_with_a_proposal(self, roots: ScopeRoots) -> None:
        with pytest.raises(SEInterviewRecordUnsettled):
            InterviewReview(roots).confirm(proposed_record(), "Ana", TODAY)

    @pytest.mark.parametrize("person", ["", "   ", "\n\t"])
    def test_confirm_refuses_a_blank_name(self, roots: ScopeRoots, person: str) -> None:
        with pytest.raises(SEInterviewConfirmerMissing):
            InterviewReview(roots).confirm(settled_record(), person, TODAY)

    def test_a_review_with_a_pending_topic_refuses_and_writes_nothing(
        self, record_path: Path, reviewer: Reviewer
    ) -> None:
        InterviewRecordFile().write(record_path, pending_record())
        before = record_path.read_bytes()
        review, probe = reviewer(["yes", "Ana"])
        assert review.review() == ExitCode.FAILURE
        output = probe.output.getvalue()
        assert "FT-01" in output
        assert InterviewReview.NOT_YET in output
        assert record_path.read_bytes() == before

    def test_a_review_with_a_proposal_refuses_and_writes_nothing(self, record_path: Path, reviewer: Reviewer) -> None:
        InterviewRecordFile().write(record_path, proposed_record())
        before = record_path.read_bytes()
        review, probe = reviewer(["yes", "Ana"])
        assert review.review() == ExitCode.FAILURE
        assert InterviewReview.NOT_YET in probe.output.getvalue()
        assert record_path.read_bytes() == before

    def test_a_settled_record_declined_stays_in_review(self, record_path: Path, reviewer: Reviewer) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, probe = reviewer(["no"])
        assert review.review() == ExitCode.SUCCESS
        assert InterviewReview.STAYS in probe.output.getvalue()
        assert stored(record_path).status == RecordStatus.IN_REVIEW

    @pytest.mark.parametrize("answer", ["no", "n", "maybe", ""])
    def test_an_answer_that_is_not_a_yes_keeps_the_record_in_review(
        self, record_path: Path, reviewer: Reviewer, answer: str
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, _ = reviewer([answer])
        assert review.review() == ExitCode.SUCCESS
        assert stored(record_path).status == RecordStatus.IN_REVIEW

    def test_the_end_of_input_keeps_the_record_in_review(self, record_path: Path, reviewer: Reviewer) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, probe = reviewer([])
        assert review.review() == ExitCode.SUCCESS
        assert InterviewReview.STAYS in probe.output.getvalue()
        assert stored(record_path).status == RecordStatus.IN_REVIEW

    def test_a_second_declined_review_leaves_the_file_byte_for_byte_the_same(
        self, record_path: Path, reviewer: Reviewer
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        reviewer(["no"])[0].review()
        first = record_path.read_bytes()
        reviewer(["no"])[0].review()
        assert record_path.read_bytes() == first

    @pytest.mark.parametrize("answer", ["yes", "y", " YES ", "Yes"])
    def test_a_yes_and_a_name_write_the_confirmed_record(
        self, record_path: Path, reviewer: Reviewer, answer: str
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, probe = reviewer([answer, "Ana"])
        assert review.review() == ExitCode.SUCCESS
        confirmed = stored(record_path)
        assert confirmed.status == RecordStatus.CONFIRMED
        assert confirmed.confirmed_by == "Ana"
        assert confirmed.confirmed_on == TODAY
        output = probe.output.getvalue()
        assert "Confirmed" in output
        assert f"{TODAY.isoformat()} by Ana." in output
        assert InterviewReview.NEXT_STEP in output

    @pytest.mark.parametrize("name", ["", "   "])
    def test_a_blank_name_keeps_the_record_in_review(self, record_path: Path, reviewer: Reviewer, name: str) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, probe = reviewer(["yes", name])
        assert review.review() == ExitCode.FAILURE
        assert InterviewReview.NO_NAME in probe.output.getvalue()
        assert stored(record_path).status == RecordStatus.IN_REVIEW

    def test_a_missing_name_at_the_end_of_input_keeps_the_record_in_review(
        self, record_path: Path, reviewer: Reviewer
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        review, _ = reviewer(["yes"])
        assert review.review() == ExitCode.FAILURE
        assert stored(record_path).status == RecordStatus.IN_REVIEW

    def test_a_harness_key_that_differs_from_the_record_is_listed_and_blocks_the_confirmation(
        self, roots: ScopeRoots, record_path: Path, reviewer: Reviewer
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record("github"))
        (roots.project / "harness.yaml").write_text("git:\n  host: gitlab\n", encoding="utf-8")
        before = record_path.read_bytes()
        review, probe = reviewer(["yes", "Ana"])
        assert review.review() == ExitCode.FAILURE
        assert "git.host" in probe.output.getvalue()
        assert record_path.read_bytes() == before

    def test_an_already_confirmed_record_is_reported_and_not_written(
        self, record_path: Path, reviewer: Reviewer
    ) -> None:
        confirmed = settled_record().model_copy(
            update={"status": RecordStatus.CONFIRMED, "confirmed_by": "Bea", "confirmed_on": DAY}
        )
        InterviewRecordFile().write(record_path, confirmed)
        before = record_path.read_bytes()
        review, probe = reviewer(["yes", "Ana"])
        assert review.review() == ExitCode.SUCCESS
        assert f"{DAY.isoformat()} by Bea" in probe.output.getvalue()
        assert record_path.read_bytes() == before

    def test_with_no_terminal_the_review_is_refused_and_nothing_is_written(
        self, record_path: Path, reviewer: Reviewer
    ) -> None:
        InterviewRecordFile().write(record_path, settled_record())
        before = record_path.read_bytes()
        review, _ = reviewer(["yes", "Ana"], interactive=False)
        with pytest.raises(SETerminalNonInteractiveError):
            review.review()
        assert record_path.read_bytes() == before
