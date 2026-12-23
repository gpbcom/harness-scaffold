from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.check.refusal.helpers import RefusalProject


class TestUsageRefusal:
    def test_the_tree_with_an_uncited_persona_has_no_structural_finding(self, tmp_path: Path) -> None:
        project = RefusalProject(tmp_path, persona=True)

        assert project.run() == (ExitCode.SUCCESS, "")

    def test_an_uncited_persona_with_no_terminal_and_no_record_fails_with_one_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, persona=True)
        before = project.pages()

        code, out, keys = project.session(monkeypatch, answers="1\n", interactive=False)

        assert code == ExitCode.FAILURE
        assert project.failures(out) == [
            project.refusal(project.UNCITED, "usage", project.USAGE_FINDING),
            project.result(1),
        ]
        assert keys.tell() == 0
        assert project.pages() == before

    @pytest.mark.parametrize("answers", ["s\n", "4\nSomething different\nn\n"])
    def test_a_skipped_or_freely_answered_usage_question_fails(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answers: str
    ) -> None:
        project = RefusalProject(tmp_path, persona=True)
        before = project.pages()

        code, out, _ = project.session(monkeypatch, answers=answers)

        assert code == ExitCode.FAILURE
        assert project.refusal(project.UNCITED, "usage", project.USAGE_FINDING) in out.splitlines()
        assert any(line.endswith("Result FAIL. Exit code 1.") for line in out.splitlines())
        assert project.pages() == before

    @pytest.mark.parametrize("answers", ["k\n", "3\n"])
    def test_a_kept_usage_question_passes(self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answers: str) -> None:
        project = RefusalProject(tmp_path, persona=True)

        code, out, _ = project.session(monkeypatch, answers=answers)

        assert code == ExitCode.SUCCESS
        assert "Question 1 of 1  usage" in out
        assert project.failures(out) == []
