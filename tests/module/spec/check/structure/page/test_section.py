from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.page.section import SpecSectionCheck
from hscaffold.module.spec.tree.tree import SpecTree

TEMPLATE = ["## Summary", "## Preconditions", "## Main flow"]
UC = "uc-f4-01-create.md"


def _tree(folder: Path, pages: Dict[str, str]) -> SpecTree:
    for name, text in pages.items():
        (folder / name).write_text(text, encoding="utf-8")
    tree = SpecTree(folder)
    for path in tree.paths():
        tree.add(path)
    return tree


def _check(folder: Path, pages: Dict[str, str]) -> List[SpecFinding]:
    return SpecSectionCheck({"uc": TEMPLATE}).check(_tree(folder, pages))


def _finding(page: str, line: int, message: str) -> SpecFinding:
    return SpecFinding(page=page, line=line, check=SpecCheckName.SECTIONS, message=message)


CLEAN = "# Title\n\n## Summary\n\nText.\n\n## Preconditions\n\nNone: nothing.\n\n## Main flow\n\n1. Go.\n"


class TestSpecSectionCheck:
    def test_a_page_with_all_its_sections_in_order_passes(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {UC: CLEAN}) == []

    def test_the_check_is_named_sections(self) -> None:
        assert SpecSectionCheck.NAME == SpecCheckName.SECTIONS

    def test_a_blank_section_is_reported_at_its_heading(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\nText.\n\n## Preconditions\n\n## Main flow\n\n1. Go.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 7, '"## Preconditions" is blank. Write it, or "None" with a reason.')
        ]

    @pytest.mark.parametrize(
        "body",
        ["<!-- to fill -->\n", "### Sub heading\n", "\n\n", "<!--\nmany\nlines\n-->\n\n### Sub\n"],
        ids=["comment", "sub-heading", "blank-lines", "comment-and-sub-heading"],
    )
    def test_a_section_with_only_comments_or_headings_is_blank(self, tmp_path: Path, body: str) -> None:
        text = f"# Title\n\n## Summary\n\nText.\n\n## Preconditions\n\n{body}\n## Main flow\n\n1. Go.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 7, '"## Preconditions" is blank. Write it, or "None" with a reason.')
        ]

    def test_a_section_holding_only_a_code_block_is_not_blank(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\n```text\nx\n```\n\n## Preconditions\n\nNone: nothing.\n\n## Main flow\n\nGo.\n"
        assert _check(tmp_path, {UC: text}) == []

    def test_none_with_a_reason_is_not_blank(self, tmp_path: Path) -> None:
        text = CLEAN.replace("None: nothing.", "None: the command makes no network call.")
        assert _check(tmp_path, {UC: text}) == []

    def test_a_missing_section_is_reported_at_the_title(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\nText.\n\n## Main flow\n\n1. Go.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 1, '"## Preconditions" is missing. Add it in the order of the template.')
        ]

    def test_a_repeated_section_is_reported_at_each_later_heading(self, tmp_path: Path) -> None:
        text = CLEAN + "\n## Main flow\n\nAgain.\n\n## Main flow\n\nThrice.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 15, '"## Main flow" appears twice. Keep one.'),
            _finding(UC, 19, '"## Main flow" appears twice. Keep one.'),
        ]

    def test_an_added_section_is_reported_at_its_heading(self, tmp_path: Path) -> None:
        text = CLEAN + "\n## Notes\n\nExtra.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 15, '"## Notes" is not in the template. Remove it, or add it to the template.')
        ]

    def test_a_misplaced_section_is_reported_at_its_heading(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\nText.\n\n## Main flow\n\n1. Go.\n\n## Preconditions\n\nNone: nothing.\n"
        assert _check(tmp_path, {UC: text}) == [
            _finding(UC, 11, '"## Preconditions" is out of order. Put it before "## Main flow".')
        ]

    def test_a_page_whose_kind_has_no_template_is_reported_once(self, tmp_path: Path) -> None:
        name = "nfr-f4-01-speed.md"
        text = "# Title\n\n## Anything\n\n\n## Other\n"
        assert _check(tmp_path, {name: text}) == [
            _finding(name, 1, "No template for its kind NFR. Add one, or rename the page.")
        ]

    def test_a_kind_missing_from_the_templates_is_reported_once(self, tmp_path: Path) -> None:
        tree = _tree(tmp_path, {"br-f4-01-rule.md": "# Title\n\n## Statement\n\nText.\n"})
        assert SpecSectionCheck({"uc": TEMPLATE}).check(tree) == [
            _finding("br-f4-01-rule.md", 1, "No template for its kind BR. Add one, or rename the page.")
        ]

    def test_a_readme_is_skipped(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {"README.md": "# Title\n\n## Whatever\n"}) == []

    def test_a_page_with_no_id_is_skipped(self, tmp_path: Path) -> None:
        assert _check(tmp_path, {"notes.md": "# Title\n\n## Whatever\n"}) == []

    def test_findings_come_in_page_then_line_order(self, tmp_path: Path) -> None:
        blank = "# Title\n\n## Summary\n\n## Preconditions\n\nNone: x.\n\n## Main flow\n\nGo.\n"
        findings = _check(tmp_path, {"uc-f4-02-b.md": blank, "uc-f4-01-a.md": blank + "\n## Notes\n\nX.\n"})
        assert [(finding.page, finding.line) for finding in findings] == [
            ("uc-f4-01-a.md", 3),
            ("uc-f4-01-a.md", 13),
            ("uc-f4-02-b.md", 3),
        ]

    def test_a_page_that_fits_an_alternative_has_no_finding(self, tmp_path: Path) -> None:
        other = ["## Summary", "## Main flow"]
        text = "# Title\n\n## Summary\n\nText.\n\n## Main flow\n\n1. Go.\n"
        check = SpecSectionCheck({"uc": TEMPLATE}, {"uc": [other]})
        assert check.check(_tree(tmp_path, {UC: text})) == []

    def test_a_page_that_fits_none_is_judged_against_the_headings_with_the_fewest_findings(
        self, tmp_path: Path
    ) -> None:
        far = ["## Alpha", "## Beta", "## Gamma", "## Delta"]
        near = ["## Summary", "## Main flow", "## Notes"]
        text = "# Title\n\n## Summary\n\nText.\n\n## Main flow\n\n1. Go.\n"
        check = SpecSectionCheck({"uc": far}, {"uc": [near]})
        assert check.check(_tree(tmp_path, {UC: text})) == [
            _finding(UC, 1, '"## Notes" is missing. Add it in the order of the template.')
        ]

    def test_on_a_tie_the_first_list_in_order_wins(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\nText.\n"
        check = SpecSectionCheck({"uc": ["## Summary", "## One"]}, {"uc": [["## Summary", "## Two"]]})
        assert check.check(_tree(tmp_path, {UC: text})) == [
            _finding(UC, 1, '"## One" is missing. Add it in the order of the template.')
        ]

    def test_a_kind_with_no_alternatives_behaves_as_without_them(self, tmp_path: Path) -> None:
        text = "# Title\n\n## Summary\n\nText.\n\n## Main flow\n\n1. Go.\n"
        with_none = SpecSectionCheck({"uc": TEMPLATE}, {"nfr": [["## X"]]})
        without = SpecSectionCheck({"uc": TEMPLATE})
        tree = _tree(tmp_path, {UC: text})
        assert with_none.check(tree) == without.check(tree)
        assert without.check(tree) == [
            _finding(UC, 1, '"## Preconditions" is missing. Add it in the order of the template.')
        ]
