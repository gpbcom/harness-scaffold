from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.check.refusal.helpers import RefusalProject


class TestDuplicateRefusal:
    def test_the_tree_with_a_pair_has_no_structural_finding(self, tmp_path: Path) -> None:
        project = RefusalProject(tmp_path, pair=True)

        assert project.run() == (ExitCode.SUCCESS, "")

    def test_a_pair_with_no_terminal_and_no_record_fails_with_one_line(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        project = RefusalProject(tmp_path, pair=True)
        before = project.pages()

        code, out, keys = project.session(monkeypatch, answers="2\n", interactive=False)

        assert code == ExitCode.FAILURE
        assert project.failures(out) == [
            project.refusal(project.CUSTOMER, "duplicate", project.DUPLICATE_FINDING),
            project.result(1),
        ]
        assert keys.tell() == 0
        assert project.pages() == before

    @pytest.mark.parametrize("answers", ["s\n", "4\nSomething different\nn\n"])
    def test_a_skipped_or_free_answer_refuses(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, answers: str
    ) -> None:
        project = RefusalProject(tmp_path, pair=True)
        before = project.pages()

        code, out, _ = project.session(monkeypatch, answers=answers)

        assert code == ExitCode.FAILURE
        assert "Question 1 of 1  duplicate" in out
        assert project.failures(out) == [
            project.refusal(project.CUSTOMER, "duplicate", project.DUPLICATE_FINDING),
            project.result(1),
        ]
        assert any(line.endswith("Result FAIL. Exit code 1.") for line in out.splitlines())
        assert project.pages() == before

    @pytest.mark.parametrize("broken", [False, True])
    def test_an_option_picked_passes_with_the_structural_code(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, broken: bool
    ) -> None:
        project = RefusalProject(tmp_path, pair=True)
        if broken:
            project.replace(project.RULE_TWO, "Filled in.", "See [it](missing.md).")

        code, out, _ = project.session(monkeypatch, answers="2\n")

        assert code == (ExitCode.FAILURE if broken else ExitCode.SUCCESS)
        assert "Question 1 of 1  duplicate" in out
        assert "unanswered" not in out
