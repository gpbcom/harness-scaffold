from __future__ import annotations

import logging
from pathlib import Path

import pytest

from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.module.spec.usage.usage import UsageCheck
from tests.module.spec.usage.usage.helpers import UsageProject


class TestFinding:
    @pytest.mark.parametrize(
        ("write", "text"),
        [
            ("persona", "U01 Buyer is cited by no use case and no business rule."),
            ("entity", "E-F4-01 Invoice is cited by no use case and no business rule."),
        ],
    )
    def test_a_finding_names_the_id_and_the_name_on_the_title_line(self, tmp_path: Path, write: str, text: str) -> None:
        project = UsageProject(tmp_path)
        relative = getattr(project, write)()
        project.use_case()
        tree = project.tree()
        check = UsageCheck()

        finding = check.finding(check.unused(tree)[0], tree)

        assert finding.check is ClarificationCheck.USAGE
        assert finding.page == relative
        assert finding.line == 3
        assert finding.finding == text

    def test_the_options_are_cite_then_remove_then_keep(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.use_case()

        finding = UsageCheck().questions(project.tree(), project.config())[0]

        assert [option.label for option in finding.options] == [
            "Cite it where it is used",
            "Remove its page",
            "Keep it as it is",
        ]
        assert [option.edit for option in finding.options] == [None, None, None]
        assert [option.free for option in finding.options] == [False, False, False]
        assert finding.recommended == 1

    def test_the_questions_follow_the_order_of_the_unused_pages(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.entity()
        project.persona(2, "Seller")
        project.persona(1, "Buyer")
        project.use_case()
        check = UsageCheck()
        tree = project.tree()

        found = check.questions(tree, project.config())

        assert len(found) == 3
        assert [finding.page for finding in found] == [document.relative for document in check.unused(tree)]

    def test_a_tree_whose_pages_are_all_used_gives_no_finding(self, tmp_path: Path) -> None:
        project = UsageProject(tmp_path)
        project.persona()
        project.entity()
        project.use_case("U01 writes E-F4-01.")

        assert UsageCheck().questions(project.tree(), project.config()) == []

    def test_the_check_writes_no_file_and_logs_no_page_text(
        self, tmp_path: Path, caplog: pytest.LogCaptureFixture
    ) -> None:
        project = UsageProject(tmp_path)
        project.persona(body="Zanzibar is where they buy.")
        project.use_case()
        before = project.snapshot()

        with caplog.at_level(logging.DEBUG):
            UsageCheck().questions(project.tree(), project.config())

        assert project.snapshot() == before
        assert "Zanzibar" not in caplog.text
