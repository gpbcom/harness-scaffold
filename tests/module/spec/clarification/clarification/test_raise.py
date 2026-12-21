from __future__ import annotations

import logging
from pathlib import Path
from typing import List, Set, Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.text import TextFile
from hscaffold.model.module.spec.clarification.enums import ClarificationCheck, ClarificationMode
from hscaffold.model.module.spec.clarification.finding.finding import ClarificationFinding
from hscaffold.model.module.spec.clarification.option.option import ClarificationOption
from hscaffold.module.spec.clarification.clarification import SpecClarification
from tests.module.spec.clarification.clarification.helpers import ClarificationProject
from tests.module.spec.clarification.clarification.stand_in_check import StandInCheck


class TestRaise:
    def test_the_questions_are_sorted_and_numbered_from_the_first(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        first = project.finding(line=3, check=ClarificationCheck.DRIFT, text="Drift.")
        second = project.finding(line=3, text="A finding.")
        third = project.finding(line=3, text="B finding.")
        fourth = project.second()
        elsewhere = ClarificationFinding(
            check=ClarificationCheck.WORDING,
            page="0-missing.md",
            line=9,
            finding="Elsewhere.",
            options=[ClarificationOption(label="One"), ClarificationOption(label="Two")],
        )
        _, questions = project.raised(fourth, third, second, first, elsewhere)
        assert [question.id for question in questions] == ["Q-001", "Q-002", "Q-003", "Q-004", "Q-005"]
        assert [(question.page, question.line, question.check.value, question.finding) for question in questions] == [
            ("0-missing.md", 9, "wording", "Elsewhere."),
            ("a.md", 3, "drift", "Drift."),
            ("a.md", 3, "wording", "A finding."),
            ("a.md", 3, "wording", "B finding."),
            ("a.md", 4, "wording", "The cards are not defined."),
        ]

    def test_the_digest_is_the_one_of_the_line_and_of_an_empty_text_when_it_is_not_in_the_tree(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        elsewhere = ClarificationFinding(
            check=ClarificationCheck.WORDING,
            page="0-missing.md",
            line=9,
            finding="Elsewhere.",
            options=[ClarificationOption(label="One"), ClarificationOption(label="Two")],
        )
        beyond = project.finding(line=3)
        beyond = ClarificationFinding(
            check=beyond.check, page=beyond.page, line=40, finding="Beyond.", options=beyond.options
        )
        _, questions = project.raised(elsewhere, project.finding(line=3), beyond)
        digests = {question.finding: question.text_digest for question in questions}
        text = TextFile()
        assert digests["The word quickly is vague."] == text.digest(b"The board should update quickly.")
        assert digests["Elsewhere."] == text.digest(b"")
        assert digests["Beyond."] == text.digest(b"")

    def test_a_free_option_is_added_last_and_only_once(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        own = ClarificationFinding(
            check=ClarificationCheck.WORDING,
            page="a.md",
            line=4,
            finding="Has its own.",
            options=[ClarificationOption(label="Change it"), ClarificationOption(label="Write it", free=True)],
        )
        flow, questions = project.raised(project.finding(), own)
        plain, with_own = questions
        assert [option.free for option in plain.options] == [False, False, True]
        assert plain.options[-1].label == SpecClarification.FREE_LABEL
        assert plain.options[-1].edit is None
        assert [option.label for option in with_own.options] == ["Change it", "Write it"]
        again = flow.raise_all([project.check(project.finding())], project.config)
        assert [option.free for option in again[0].options] == [False, False, True]

    @pytest.mark.parametrize(
        ("interactive", "out_tty", "asking", "mode"),
        [
            (True, True, True, ClarificationMode.ASKED),
            (False, True, True, ClarificationMode.WARNING),
            (True, False, True, ClarificationMode.WARNING),
            (True, True, False, ClarificationMode.WARNING),
        ],
    )
    def test_the_mode_is_asked_only_in_a_terminal_that_may_ask(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
        interactive: bool,
        out_tty: bool,
        asking: bool,
        mode: ClarificationMode,
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, interactive=interactive, out_tty=out_tty)
        _, questions = project.raised(project.finding(), asking=asking)
        assert [question.mode for question in questions] == [mode]

    def test_raising_writes_nothing_and_asks_nothing(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        before = project.files()
        flow = project.clarification()
        assert flow.notices == []
        flow.raise_all([project.check(project.finding())], project.config)
        assert project.files() == before
        assert project.keys.tell() == 0
        assert project.out.getvalue() == ""

    def test_a_kept_question_is_not_raised_again_even_when_its_line_moved(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        first = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        (answered,) = first.asked(first.finding())
        assert answered.is_closed
        moved_lines = ["# Board", "", "A new line.", *first.LINES[2:]]
        moved = ClarificationProject(monkeypatch, tmp_path, lines=moved_lines)
        _, questions = moved.raised(moved.finding(line=4))
        assert questions == []

    def test_a_kept_question_is_raised_again_once_its_text_changes(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        first = ClarificationProject(monkeypatch, tmp_path, answers="k\n")
        first.asked(first.finding())
        changed_lines = [*first.LINES[:2], "The board should refresh slowly.", first.LINES[3]]
        changed = ClarificationProject(monkeypatch, tmp_path, lines=changed_lines)
        _, questions = changed.raised(changed.finding())
        assert [question.id for question in questions] == ["Q-001"]

    def test_a_skipped_question_is_raised_again(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        first = ClarificationProject(monkeypatch, tmp_path, answers="s\n")
        first.asked(first.finding())
        again = ClarificationProject(monkeypatch, tmp_path)
        _, questions = again.raised(again.finding())
        assert [question.id for question in questions] == ["Q-001"]

    def test_a_check_that_crashes_is_passed_over_with_one_warning_and_the_others_run(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        good = project.check(project.finding())
        with caplog.at_level(logging.WARNING):
            questions = flow.raise_all([project.crashing(), good], project.config)
        assert [question.finding for question in questions] == ["The word quickly is vague."]
        assert good.run_count == 1
        assert flow.notices == ["The wording check stopped with RuntimeError and was skipped."]
        warnings: List[logging.LogRecord] = [record for record in caplog.records if record.levelno == logging.WARNING]
        assert len(warnings) == 1
        assert "RuntimeError" in warnings[0].getMessage()
        assert "The check is broken." not in warnings[0].getMessage()

    def test_a_check_that_builds_a_question_with_one_option_is_passed_over_with_one_warning(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        questions = flow.raise_all([project.one_option(), project.check(project.second())], project.config)
        assert [question.line for question in questions] == [4]
        assert len(flow.notices) == 1
        assert flow.notices[0].startswith("The wording check stopped with ")
        assert flow.notices[0].endswith(" and was skipped.")

    def test_no_record_is_read_when_nothing_was_found(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        reads: List[int] = []

        def closed() -> Set[Tuple[str, str, str, str]]:
            reads.append(1)
            return set()

        monkeypatch.setattr(flow.record, "closed", closed)
        assert flow.raise_all([project.check()], project.config) == []
        assert reads == []
        flow.raise_all([project.check(project.finding())], project.config)
        assert reads == [1]

    def test_settling_nothing_prints_nothing(self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow, questions = project.raised()
        assert flow.settle(questions, 0, ExitCode.SUCCESS) == []
        assert project.out.getvalue() == ""
        assert not (tmp_path / ".hscaffold").exists()

    def test_the_notices_a_check_left_are_kept_in_the_order_of_the_checks(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        first = StandInCheck(lambda: [project.finding()], notices=["First one.", "First two."])
        second = StandInCheck(lambda: [], notices=["Second one."])
        flow.raise_all([first, second], project.config)
        assert flow.notices == ["First one.", "First two.", "Second one."]

    def test_two_checks_giving_the_same_notice_give_it_once(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        first = StandInCheck(lambda: [], notices=["Same text.", "Other text."])
        second = StandInCheck(lambda: [], notices=["Same text."])
        flow.raise_all([first, second], project.config)
        assert flow.notices == ["Same text.", "Other text."]

    def test_a_check_that_crashes_adds_only_its_skipped_notice(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        crashing = project.crashing()
        crashing.notices = ["Never read."]
        flow.raise_all([crashing], project.config)
        assert flow.notices == ["The wording check stopped with RuntimeError and was skipped."]

    def test_settling_without_a_question_writes_every_notice_and_keeps_the_exit_code(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        check = StandInCheck(lambda: [], notices=["A glossary page cannot be read.", "A hint."])
        questions = flow.raise_all([check], project.config)
        assert flow.settle(questions, 0, ExitCode.SUCCESS) == []
        written = project.out.getvalue()
        assert "WARN  A glossary page cannot be read." in written
        assert "WARN  A hint." in written

    def test_the_notices_of_a_check_that_ran_come_after_those_of_a_check_that_stopped(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path)
        flow = project.clarification()
        ran = StandInCheck(lambda: [project.finding()], notices=["Pages were skipped.", "An agent is down."])
        flow.raise_all([project.crashing(), ran], project.config)
        assert flow.notices == [
            "The wording check stopped with RuntimeError and was skipped.",
            "Pages were skipped.",
            "An agent is down.",
        ]

    def test_settling_a_question_prints_the_notices_of_a_check_that_ran_and_keeps_the_exit_code(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path: Path
    ) -> None:
        project = ClarificationProject(monkeypatch, tmp_path, interactive=False)
        flow = project.clarification()
        ran = StandInCheck(lambda: [project.finding()], notices=["The agent cannot be reached."])
        questions = flow.raise_all([ran], project.config)
        code = ExitCode.SUCCESS
        settled = flow.settle(questions, 0, code)
        assert [question.finding for question in settled] == ["The word quickly is vague."]
        assert "WARN  The agent cannot be reached." in project.out.getvalue()
        assert code is ExitCode.SUCCESS
