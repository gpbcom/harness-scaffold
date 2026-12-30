from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.reference.id import SpecIdCheck
from hscaffold.module.spec.tree.tree import SpecTree

BR_DIR = "02-functional/f04-specifications/business-rules"
FOOTER = "No ID in the file name. Start it with the ID of the page."


def _tree(folder: Path, files: Dict[str, str]) -> SpecTree:
    tree = SpecTree(folder)
    for relative, text in files.items():
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        tree.add(path)
    return tree


def _found(folder: Path, files: Dict[str, str]) -> List[SpecFinding]:
    return SpecIdCheck().check(_tree(folder, files))


def _rows(findings: List[SpecFinding]) -> List[Tuple[str, int, str]]:
    return sorted((finding.page, finding.line, finding.message) for finding in findings)


class TestSpecIdCheck:
    def test_the_check_is_named_ids(self) -> None:
        assert SpecIdCheck.NAME == SpecCheckName.IDS

    def test_a_clean_tree_of_every_kind_has_no_finding(self, tmp_path: Path) -> None:
        files = {
            f"{BR_DIR}/br-f4-01-one-page.md": "# 📏 BR-F4-01 One page\n\nSee D29, Q6, REQ-T01-01 and U01.\n",
            "03-technical/t01-engine-core/requirements/req-t01-01-core.md": "# 📌 REQ-T01-01 Core\n",
            "06-decisions/product/d29-choice.md": "# 📜 D29 Choice\n",
            "07-questions/q6-open.md": "# ❓ Q6 Open\n",
            "01-users/personas/u01-lead.md": "# 👤 U01 Lead\n",
        }
        assert _found(tmp_path, files) == []

    def test_findings_carry_the_ids_check(self, tmp_path: Path) -> None:
        findings = _found(tmp_path, {f"{BR_DIR}/notes.md": "# Notes\n"})
        assert [finding.check for finding in findings] == [SpecCheckName.IDS]

    def test_a_page_with_no_id_fails_at_its_title(self, tmp_path: Path) -> None:
        findings = _found(tmp_path, {f"{BR_DIR}/notes.md": "# Notes\n"})
        assert _rows(findings) == [(f"{BR_DIR}/notes.md", 1, FOOTER)]

    def test_a_page_with_no_id_is_judged_only_for_its_citations(self, tmp_path: Path) -> None:
        text = "# Notes\n\nSee BR-F9-99.\n\n# Other BR-F4-02\n"
        findings = _found(tmp_path, {f"{BR_DIR}/notes.md": text})
        assert _rows(findings) == [
            (f"{BR_DIR}/notes.md", 1, FOOTER),
            (f"{BR_DIR}/notes.md", 3, "BR-F9-99 resolves to no page."),
            (f"{BR_DIR}/notes.md", 5, "BR-F4-02 resolves to no page."),
        ]

    def test_a_readme_has_no_id_and_is_not_a_page(self, tmp_path: Path) -> None:
        assert _found(tmp_path, {"README.md": "# Specifications\n"}) == []

    def test_an_unresolved_citation_in_a_readme_is_reported_with_its_line(self, tmp_path: Path) -> None:
        findings = _found(tmp_path, {"README.md": "# Specifications\n\nSee BR-F9-99 here.\n"})
        assert _rows(findings) == [("README.md", 3, "BR-F9-99 resolves to no page.")]

    def test_an_unresolved_citation_in_a_page_is_reported_with_its_line(self, tmp_path: Path) -> None:
        text = "# 📏 BR-F4-01 One\n\nText.\nCites BR-F9-99.\n"
        findings = _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": text})
        assert _rows(findings) == [(f"{BR_DIR}/br-f4-01-one.md", 4, "BR-F9-99 resolves to no page.")]

    def test_the_same_unresolved_id_twice_on_one_line_is_one_finding(self, tmp_path: Path) -> None:
        text = "# 📏 BR-F4-01 One\n\nBR-F9-99 and BR-F9-99 again.\n"
        findings = _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": text})
        assert _rows(findings) == [(f"{BR_DIR}/br-f4-01-one.md", 3, "BR-F9-99 resolves to no page.")]

    def test_the_same_unresolved_id_on_two_lines_is_two_findings(self, tmp_path: Path) -> None:
        text = "# 📏 BR-F4-01 One\n\nBR-F9-99 first.\nBR-F9-99 second.\n"
        findings = _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": text})
        assert _rows(findings) == [
            (f"{BR_DIR}/br-f4-01-one.md", 3, "BR-F9-99 resolves to no page."),
            (f"{BR_DIR}/br-f4-01-one.md", 4, "BR-F9-99 resolves to no page."),
        ]

    def test_two_different_unresolved_ids_on_one_line_are_two_findings(self, tmp_path: Path) -> None:
        text = "# 📏 BR-F4-01 One\n\nBR-F9-99 and BR-F9-98.\n"
        findings = _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": text})
        assert _rows(findings) == [
            (f"{BR_DIR}/br-f4-01-one.md", 3, "BR-F9-98 resolves to no page."),
            (f"{BR_DIR}/br-f4-01-one.md", 3, "BR-F9-99 resolves to no page."),
        ]

    def test_an_id_in_inline_code_or_in_a_fence_is_no_citation(self, tmp_path: Path) -> None:
        text = "# 📏 BR-F4-01 One\n\nSee `BR-F9-99`.\n\n```\nBR-F9-98\n# BR-F9-97\n```\n"
        assert _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": text}) == []

    def test_two_pages_with_one_id_are_reported_on_both_files(self, tmp_path: Path) -> None:
        files = {
            f"{BR_DIR}/br-f4-01-first.md": "# 📏 BR-F4-01 First\n",
            f"{BR_DIR}/br-f4-01-second.md": "# 📏 BR-F4-01 Second\n",
        }
        assert _rows(_found(tmp_path, files)) == [
            (
                f"{BR_DIR}/br-f4-01-first.md",
                1,
                f"BR-F4-01 is also the ID of {BR_DIR}/br-f4-01-second.md. Give one of them a new ID.",
            ),
            (
                f"{BR_DIR}/br-f4-01-second.md",
                1,
                f"BR-F4-01 is also the ID of {BR_DIR}/br-f4-01-first.md. Give one of them a new ID.",
            ),
        ]

    def test_three_holders_name_the_two_others_joined_with_a_comma(self, tmp_path: Path) -> None:
        files = {f"{BR_DIR}/br-f4-01-{name}.md": f"# 📏 BR-F4-01 {name}\n" for name in ("a", "b", "c")}
        rows = _rows(_found(tmp_path, files))
        assert (
            f"{BR_DIR}/br-f4-01-a.md",
            1,
            f"BR-F4-01 is also the ID of {BR_DIR}/br-f4-01-b.md, {BR_DIR}/br-f4-01-c.md. Give one of them a new ID.",
        ) in rows
        assert len(rows) == 3

    def test_a_title_that_holds_another_id_is_reported(self, tmp_path: Path) -> None:
        files = {
            f"{BR_DIR}/br-f4-01-one.md": "# 📏 BR-F4-02 One\n",
            f"{BR_DIR}/br-f4-02-two.md": "# 📏 BR-F4-02 Two\n",
        }
        assert _rows(_found(tmp_path, files)) == [
            (
                f"{BR_DIR}/br-f4-01-one.md",
                1,
                "The title does not hold BR-F4-01, the ID of the file name.",
            )
        ]

    def test_a_title_that_holds_a_longer_id_is_reported(self, tmp_path: Path) -> None:
        files = {f"{BR_DIR}/br-f4-01-one.md": "# 📏 BR-F4-012 One\n"}
        messages = [row[2] for row in _rows(_found(tmp_path, files))]
        assert "The title does not hold BR-F4-01, the ID of the file name." in messages

    def test_a_page_with_no_title_is_left_to_the_navigation_check(self, tmp_path: Path) -> None:
        assert _found(tmp_path, {f"{BR_DIR}/br-f4-01-one.md": "Just text.\n"}) == []

    def test_a_second_heading_with_an_id_is_a_second_item(self, tmp_path: Path) -> None:
        files = {
            f"{BR_DIR}/br-f4-01-one.md": "# 📏 BR-F4-01 One\n\n# Also BR-F4-02\n",
            f"{BR_DIR}/br-f4-02-two.md": "# 📏 BR-F4-02 Two\n",
        }
        assert _rows(_found(tmp_path, files)) == [
            (
                f"{BR_DIR}/br-f4-01-one.md",
                3,
                "A second item, BR-F4-02, is in this page. Give it a page of its own.",
            )
        ]

    def test_a_second_heading_with_no_id_is_accepted(self, tmp_path: Path) -> None:
        files = {f"{BR_DIR}/br-f4-01-one.md": "# 📏 BR-F4-01 One\n\n# Appendix\n"}
        assert _found(tmp_path, files) == []

    @pytest.mark.parametrize(
        ("relative", "spec_id", "target"),
        [
            (
                "02-functional/f05-other/business-rules/br-f4-01-one.md",
                "BR-F4-01",
                "02-functional/f04-*/business-rules",
            ),
            ("02-functional/f04-specifications/data/br-f4-01-one.md", "BR-F4-01", "02-functional/f04-*/business-rules"),
            (
                "03-technical/f04-specifications/business-rules/br-f4-01-one.md",
                "BR-F4-01",
                "02-functional/f04-*/business-rules",
            ),
            ("02-functional/business-rules/br-f4-01-one.md", "BR-F4-01", "02-functional/f04-*/business-rules"),
            ("03-technical/t02-packs/requirements/req-t01-01-one.md", "REQ-T01-01", "03-technical/t01-*/requirements"),
            ("06-decisions/q6-one.md", "Q6", "07-questions"),
            ("07-questions/d29-one.md", "D29", "06-decisions"),
        ],
    )
    def test_a_page_in_the_wrong_folder_is_reported(
        self, tmp_path: Path, relative: str, spec_id: str, target: str
    ) -> None:
        findings = _found(tmp_path, {relative: f"# {spec_id} One\n"})
        assert _rows(findings) == [
            (
                relative,
                1,
                f"{spec_id} is not in the folder of its kind and owner. Move it to {target}.",
            )
        ]

    def test_a_page_in_a_deeper_sub_folder_is_accepted(self, tmp_path: Path) -> None:
        files = {f"{BR_DIR}/deeper/still/br-f4-01-one.md": "# 📏 BR-F4-01 One\n"}
        assert _found(tmp_path, files) == []

    def test_a_number_with_too_few_digits_does_not_have_the_form_of_its_kind(self, tmp_path: Path) -> None:
        findings = _found(tmp_path, {f"{BR_DIR}/br-f4-1-one.md": "# 📏 BR-F4-1 One\n"})
        assert (
            f"{BR_DIR}/br-f4-1-one.md",
            1,
            "The ID BR-F4-1 does not have the form of its kind.",
        ) in _rows(findings)

    def test_a_page_of_an_unknown_kind_is_judged_only_for_its_title_and_duplicates(self, tmp_path: Path) -> None:
        files = {"05-non-functional/anywhere/nfr-f4-01-speed.md": "# NFR-F4-01 Speed\n"}
        assert _found(tmp_path, files) == []

    def test_a_page_of_an_unknown_kind_whose_title_lacks_its_id_is_reported(self, tmp_path: Path) -> None:
        files = {"05-non-functional/anywhere/nfr-f4-01-speed.md": "# Speed\n"}
        assert _rows(_found(tmp_path, files)) == [
            (
                "05-non-functional/anywhere/nfr-f4-01-speed.md",
                1,
                "The title does not hold NFR-F4-01, the ID of the file name.",
            )
        ]

    def test_two_pages_of_an_unknown_kind_with_one_id_are_reported_on_both(self, tmp_path: Path) -> None:
        files = {
            "05-non-functional/nfr-f4-01-speed.md": "# NFR-F4-01 Speed\n",
            "05-non-functional/nfr-f4-01-size.md": "# NFR-F4-01 Size\n",
        }
        assert _rows(_found(tmp_path, files)) == [
            (
                "05-non-functional/nfr-f4-01-size.md",
                1,
                "NFR-F4-01 is also the ID of 05-non-functional/nfr-f4-01-speed.md. Give one of them a new ID.",
            ),
            (
                "05-non-functional/nfr-f4-01-speed.md",
                1,
                "NFR-F4-01 is also the ID of 05-non-functional/nfr-f4-01-size.md. Give one of them a new ID.",
            ),
        ]

    @pytest.mark.parametrize("releases_page", ["00-vision/roadmap/releases.md", "00-vision/plan.md"])
    def test_the_releases_page_needs_no_id_in_its_file_name(self, tmp_path: Path, releases_page: str) -> None:
        tree = _tree(tmp_path, {releases_page: "# Releases\n"})

        assert SpecIdCheck(releases_page=releases_page).check(tree) == []

    def test_any_other_page_with_no_id_still_fails_beside_the_releases_page(self, tmp_path: Path) -> None:
        releases_page = "00-vision/roadmap/releases.md"
        files = {
            releases_page: "# Releases\n",
            "00-vision/releases.md": "# Releases\n",
            f"{BR_DIR}/notes.md": "# Notes\n",
        }

        findings = SpecIdCheck(releases_page=releases_page).check(_tree(tmp_path, files))

        assert _rows(findings) == [("00-vision/releases.md", 1, FOOTER), (f"{BR_DIR}/notes.md", 1, FOOTER)]

    def test_the_citations_of_the_releases_page_are_still_checked(self, tmp_path: Path) -> None:
        releases_page = "00-vision/roadmap/releases.md"
        tree = _tree(tmp_path, {releases_page: "# Releases\n\nSee BR-F9-99.\n"})

        findings = SpecIdCheck(releases_page=releases_page).check(tree)

        assert _rows(findings) == [(releases_page, 3, "BR-F9-99 resolves to no page.")]

    def test_with_no_releases_page_named_a_page_with_no_id_fails(self, tmp_path: Path) -> None:
        releases_page = "00-vision/roadmap/releases.md"

        assert _rows(_found(tmp_path, {releases_page: "# Releases\n"})) == [(releases_page, 1, FOOTER)]

    def test_a_phase_page_needs_no_id_in_its_file_name(self, tmp_path: Path) -> None:
        phases_folder = "00-vision/roadmap/phases"
        tree = _tree(tmp_path, {f"{phases_folder}/01-p1-step.md": "# P1: Step 1\n"})

        assert SpecIdCheck(phases_folder=phases_folder).check(tree) == []

    def test_with_no_phases_folder_named_a_phase_page_fails(self, tmp_path: Path) -> None:
        page = "00-vision/roadmap/phases/01-p1-step.md"

        assert _rows(_found(tmp_path, {page: "# P1: Step 1\n"})) == [(page, 1, FOOTER)]

    def test_a_page_in_a_sub_folder_of_the_phases_folder_still_fails(self, tmp_path: Path) -> None:
        phases_folder = "00-vision/roadmap/phases"
        page = f"{phases_folder}/sub/02-x.md"
        tree = _tree(tmp_path, {page: "# X\n"})

        assert _rows(SpecIdCheck(phases_folder=phases_folder).check(tree)) == [(page, 1, FOOTER)]

    def test_the_citations_of_a_phase_page_are_still_checked(self, tmp_path: Path) -> None:
        phases_folder = "00-vision/roadmap/phases"
        page = f"{phases_folder}/01-p1-step.md"
        tree = _tree(tmp_path, {page: "# P1: Step 1\n\nSee BR-F9-99.\n"})

        findings = SpecIdCheck(phases_folder=phases_folder).check(tree)

        assert _rows(findings) == [(page, 3, "BR-F9-99 resolves to no page.")]
