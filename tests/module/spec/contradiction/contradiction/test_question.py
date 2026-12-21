from __future__ import annotations

from pathlib import Path

from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.module.spec.contradiction.contradiction import ContradictionCheck
from tests.module.spec.contradiction.contradiction.helpers import ContradictionProject


class TestQuestion:
    def test_with_no_ai_tool_there_is_one_finding_on_the_first_page_and_line(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)
        before = project.snapshot()

        findings = ContradictionCheck().questions(project.tree(), project.config())

        assert len(findings) == 1
        assert findings[0].check == ClarificationCheck.CONTRADICTION
        assert (findings[0].page, findings[0].line) == (project.FIRST, project.FIRST_LINE)
        assert project.snapshot() == before

    def test_the_finding_names_both_pages_lines_and_statements_and_starts_with_possible(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)

        text = ContradictionCheck().questions(project.tree(), project.config())[0].finding

        assert text.startswith("Possible")
        for page in (project.FIRST, project.SECOND):
            assert page in text
        assert f"line {project.FIRST_LINE}" in text
        assert f"line {project.SECOND_LINE}" in text
        assert "The timeout is 5 seconds" in text
        assert "The timeout is 10 seconds" in text

    def test_the_options_are_the_first_the_second_both_and_a_free_neither_in_order(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)

        options = ContradictionCheck().questions(project.tree(), project.config())[0].options

        assert [option.label for option in options] == [
            ContradictionCheck.FIRST_LABEL.format(page=project.FIRST),
            ContradictionCheck.SECOND_LABEL.format(page=project.SECOND),
            ContradictionCheck.BOTH_LABEL,
            ContradictionCheck.NEITHER_LABEL,
        ]
        assert [option.free for option in options] == [False, False, False, True]
        assert options[2].edit is None
        assert options[3].edit is None

    def test_the_first_option_gives_the_value_of_the_first_page_to_the_second(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)

        edit = ContradictionCheck().questions(project.tree(), project.config())[0].options[0].edit

        assert edit is not None
        line = project.line_of(project.SECOND, project.SECOND_LINE)
        assert line is not None
        assert (edit.page, edit.line, edit.before) == (project.SECOND, project.SECOND_LINE, line)
        assert edit.after == line.replace("10 seconds", "5 seconds")

    def test_the_second_option_mirrors_it_on_the_first_page(self, tmp_path: Path) -> None:
        project = ContradictionProject(tmp_path)

        edit = ContradictionCheck().questions(project.tree(), project.config())[0].options[1].edit

        assert edit is not None
        line = project.line_of(project.FIRST, project.FIRST_LINE)
        assert line is not None
        assert (edit.page, edit.line, edit.before) == (project.FIRST, project.FIRST_LINE, line)
        assert edit.after == line.replace("5 seconds", "10 seconds")
