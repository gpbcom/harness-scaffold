from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.spec.clarification.enums import ClarificationAnswer
from tests.module.spec.check.refusal.helpers import RefusalProject


class TestAnswered:
    def test_a_record_answering_every_finding_passes_with_no_terminal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, persona=True, pair=True)
        project.record(monkeypatch, {"usage": ClarificationAnswer.KEEP, "duplicate": 2})
        before = project.snapshot()

        code, out, keys = project.session(monkeypatch, answers="s\ns\n", interactive=False)

        assert code == ExitCode.SUCCESS
        assert out == ""
        assert keys.tell() == 0
        assert project.snapshot() == before

    def test_answers_given_in_a_terminal_pass_the_next_run_with_no_terminal(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, persona=True, pair=True)
        before = project.pages()

        first, first_out, _ = project.session(monkeypatch, answers="k\nk\n")
        second, second_out, _ = project.session(monkeypatch, interactive=False)

        assert "Question 2 of 2" in first_out
        assert first == ExitCode.SUCCESS
        assert second == ExitCode.SUCCESS
        assert second_out == ""
        assert project.pages() == before

    def test_a_contradiction_question_alone_never_changes_the_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, contradiction=True)

        code, out, _ = project.session(monkeypatch, interactive=False)

        assert code == ExitCode.SUCCESS
        assert "WARN  contradiction" in out
        assert project.failures(out) == []

    def test_an_empty_list_of_checks_runs_neither_check(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
        project = RefusalProject(tmp_path, persona=True, pair=True)

        code, out, _ = project.session(monkeypatch, interactive=False, checks=[])

        assert code == ExitCode.SUCCESS
        assert out == ""
