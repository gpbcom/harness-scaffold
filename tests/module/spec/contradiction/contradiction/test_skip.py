from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from tests.module.spec.contradiction.contradiction.helpers import ContradictionProject


class TestSkip:
    THIRD = f"{ContradictionProject.FEATURE}/business-rules/br-f4-02-third-rule.md"

    def _with_third(self, project: ContradictionProject, text: str) -> None:
        project.write(self.THIRD, text)

    @pytest.mark.parametrize(
        "text",
        [
            "# BR-F4-02 Third rule\n\nThe timeout is 20 seconds, see UC-F4-01, BR-F4-01 and BR-F4-99.\n",
            "# BR-F4-09 Third rule\n\nThe timeout is 20 seconds, see UC-F4-01 and BR-F4-01.\n",
        ],
        ids=["unknown-cited-id", "title-with-another-id"],
    )
    def test_a_page_whose_ids_check_fails_is_left_out_and_named_in_one_notice(self, tmp_path: Path, text: str) -> None:
        project = ContradictionProject(tmp_path)
        self._with_third(project, text)
        before = project.snapshot()
        check = ContradictionCheck()

        findings = check.questions(project.tree(), project.config())

        assert [(found.page, found.line) for found in findings] == [(project.FIRST, project.FIRST_LINE)]
        assert "20 seconds" not in findings[0].finding
        assert check.notices == [ContradictionCheck.SKIPPED_NOTICE.format(count=1, pages=self.THIRD)]
        assert project.snapshot() == before

    def test_the_notices_are_reset_at_each_call(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        self._with_third(project, "# BR-F4-02 Third rule\n\nThe timeout is 20 seconds, see BR-F4-99.\n")
        check = ContradictionCheck()
        check.questions(project.tree(), project.config())
        assert len(check.notices) == 1

        check.questions(project.tree(), project.config())

        assert len(check.notices) == 1

    def test_a_corpus_whose_pages_all_pass_has_no_notice(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        check = ContradictionCheck()

        check.questions(project.tree(), project.config())

        assert check.notices == []
