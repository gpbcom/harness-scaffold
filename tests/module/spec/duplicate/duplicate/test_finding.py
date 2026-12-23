from __future__ import annotations

from pathlib import Path
from typing import Callable

import pytest

from hscaffold.model.module.spec.clarification.enums import ClarificationCheck
from hscaffold.model.module.spec.duplicate.enums import DuplicateStatus
from hscaffold.module.spec.duplicate.duplicate import DuplicateCheck
from hscaffold.module.spec.duplicate.exception import SEDuplicateError
from tests.module.spec.duplicate.duplicate.helpers import DuplicateProject


class TestFinding:
    def _customers(self, project: DuplicateProject) -> None:
        project.entity(1, "Customer")
        project.entity(2, "Customers")

    def _same_name(self, project: DuplicateProject) -> str:
        first = project.entity(1, "Customer")
        second = project.entity(2, "Customers")
        return f"entity: E-F4-01 Customer ({first}) and E-F4-02 Customers ({second}) have the same name."

    def _same_fields(self, project: DuplicateProject) -> str:
        first = project.entity(1, "Buyer", fields=project.FIELDS)
        second = project.entity(2, "Client", fields=project.FIELDS)
        return f"entity: E-F4-01 Buyer ({first}) and E-F4-02 Client ({second}) share the fields email, id, name."

    def _alias(self, project: DuplicateProject) -> str:
        first = project.persona(1, "Buyer")
        second = project.persona(2, "Purchaser")
        project.glossary(["| Buyer | Someone who buys. | Purchaser |"])
        return f"persona: U01 Buyer ({first}) and U02 Purchaser ({second}) are a name and its glossary alias."

    def _same_use_cases(self, project: DuplicateProject) -> str:
        first = project.persona(1, "Buyer")
        second = project.persona(2, "Client")
        project.use_case(1, "Done by U01 and U02.")
        project.use_case(2, "Done by U01 and U02.")
        return (
            f"persona: U01 Buyer ({first}) and U02 Client ({second}) "
            "are cited by the same use cases UC-F4-01, UC-F4-02."
        )

    def _name_and_fields(self, project: DuplicateProject) -> str:
        first = project.entity(1, "Customer", fields=project.FIELDS)
        second = project.entity(2, "Customers", fields=project.FIELDS)
        return (
            f"entity: E-F4-01 Customer ({first}) and E-F4-02 Customers ({second}) "
            "have the same name, share the fields email, id, name."
        )

    @pytest.mark.parametrize(
        "build",
        [_same_name, _same_fields, _alias, _same_use_cases, _name_and_fields],
        ids=["name", "fields", "alias", "use-cases", "two-reasons"],
    )
    def test_a_possible_pair_is_told_with_both_pages_ids_and_what_they_share(
        self, tmp_path: Path, build: Callable[[TestFinding, DuplicateProject], str]
    ) -> None:
        project = DuplicateProject(tmp_path)
        told = build(self, project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        finding = check.finding(tree, pair)

        assert finding.finding == f"Possible duplicate {told}"

    def test_a_confirmed_pair_is_told_as_confirmed(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        told = self._same_name(project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        finding = check.finding(tree, pair.with_status(DuplicateStatus.CONFIRMED))

        assert finding.finding == f"Confirmed duplicate {told}"

    def test_the_finding_sits_on_the_title_line_of_the_first_page(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        finding = check.finding(tree, pair)

        assert finding.check == ClarificationCheck.DUPLICATE
        assert (finding.page, finding.line) == (pair.first, project.TITLE_LINE)

    def test_the_options_are_merge_differ_and_alias_in_order(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        options = check.finding(tree, pair).options

        assert [option.label for option in options] == [
            DuplicateCheck.MERGE_LABEL.format(second_id="E-F4-02", first_id="E-F4-01"),
            DuplicateCheck.DIFFER_LABEL,
            DuplicateCheck.ALIAS_LABEL.format(second_name="Customers", first_name="Customer"),
        ]
        assert [option.free for option in options] == [False, False, False]
        assert options[1].edit is None
        assert options[1].more_edits == []

    def test_the_merge_holds_the_first_edit_and_the_others_beside_it(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        rule = project.rule(1, "Each E-F4-02 has an address.")
        case = project.use_case(1, "Creates one E-F4-02.\nThen reads E-F4-02 again.")
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        merge = check.finding(tree, pair).options[0]

        assert merge.edit is not None
        edits = [merge.edit, *merge.more_edits]
        assert [(edit.page, edit.line, edit.before, edit.after) for edit in edits] == [
            (rule, project.BODY_LINE, "Each E-F4-02 has an address.", "Each E-F4-01 has an address."),
            (case, project.BODY_LINE, "Creates one E-F4-02.", "Creates one E-F4-01."),
            (case, project.BODY_LINE + 1, "Then reads E-F4-02 again.", "Then reads E-F4-01 again."),
        ]

    def test_a_merge_of_a_page_nothing_cites_has_no_edit(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        merge = check.finding(tree, pair).options[0]

        assert merge.edit is None
        assert merge.more_edits == []

    def test_the_alias_option_adds_the_second_name_to_the_glossary_row_of_the_first(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        row = "| Customer | Someone who pays. | Client |"
        glossary = project.glossary([row])
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        edit = check.finding(tree, pair).options[2].edit

        assert edit is not None
        assert (edit.page, edit.before) == (glossary, row)
        assert project.lines(glossary)[edit.line - 1] == row
        assert "Client" in edit.after
        assert "Customers" in edit.after

    def test_the_alias_option_has_no_edit_without_a_glossary(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        tree = project.tree()
        check = DuplicateCheck()
        [pair] = check.candidates(tree)

        assert check.finding(tree, pair).options[2].edit is None

    def test_a_first_page_that_is_not_in_the_tree_is_refused(self, tmp_path: Path) -> None:
        project = DuplicateProject(tmp_path)
        self._customers(project)
        check = DuplicateCheck()
        [pair] = check.candidates(project.tree())
        (project.specs / pair.first).unlink()

        with pytest.raises(SEDuplicateError):
            check.finding(project.tree(), pair)
