from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional, Tuple

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.module.spec.check.structure.page.navigation import SpecNavigationCheck
from hscaffold.module.spec.tree.tree import SpecTree


class TestSpecNavigationCheck:
    PAGE = "area/br-f4-08-rule.md"
    README = "area/README.md"
    BREADCRUMB = "🏠 [Home](../README.md) › 📏 [Area](README.md) › BR-F4-08"
    FOOTER = "[⬆️ Up](README.md)"
    CONTENTS = "# Area\n\n## Contents\n\n| 📏 | [BR-F4-08](br-f4-08-rule.md) | Rule | 🔄 |\n"

    @staticmethod
    def build(root: Path, files: Dict[str, str]) -> SpecTree:
        folder = root / "specs"
        folder.mkdir(parents=True, exist_ok=True)
        for relative, content in files.items():
            path = folder / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        tree = SpecTree(folder)
        for path in sorted(folder.rglob("*.md")):
            tree.add(path)
        return tree

    @staticmethod
    def judge(tree: SpecTree) -> List[Tuple[str, int, SpecCheckName, str]]:
        return [(f.page, f.line, f.check, f.message) for f in SpecNavigationCheck().check(tree)]

    def page(
        self,
        breadcrumb: bool = True,
        title: bool = True,
        status: bool = True,
        footer: bool = True,
    ) -> str:
        lines: List[str] = []
        if breadcrumb:
            lines += [self.BREADCRUMB, ""]
        if title:
            lines += ["# 📏 BR-F4-08 Rule", ""]
        if status:
            lines += ["**Status:** 🔄 proposed", ""]
        lines += ["## Statement", "", "Text."]
        if footer:
            lines += ["", "---", "", self.FOOTER]
        return "\n".join(lines) + "\n"

    def run(self, root: Path, page: str, readme: Optional[str] = None) -> List[Tuple[str, int, SpecCheckName, str]]:
        files = {self.PAGE: page, self.README: self.CONTENTS if readme is None else readme}
        return self.judge(self.build(root, files))

    def test_the_check_is_named_navigation(self) -> None:
        assert SpecNavigationCheck.NAME == SpecCheckName.NAVIGATION

    def test_a_clean_page_has_no_finding(self, tmp_path: Path) -> None:
        assert self.run(tmp_path, self.page()) == []

    def test_a_page_with_no_breadcrumb_is_reported_at_line_1(self, tmp_path: Path) -> None:
        assert self.run(tmp_path, self.page(breadcrumb=False)) == [
            (
                self.PAGE,
                1,
                SpecCheckName.NAVIGATION,
                "No breadcrumb. Start the page with the links from the home page down to its folder.",
            )
        ]

    def test_a_page_with_no_title_is_reported_at_line_1(self, tmp_path: Path) -> None:
        found = self.run(tmp_path, self.page(title=False, status=False))
        assert (self.PAGE, 1, SpecCheckName.NAVIGATION, 'No title. Write one "# " heading.') in found

    def test_a_page_with_no_status_line_is_reported_at_its_title(self, tmp_path: Path) -> None:
        assert self.run(tmp_path, self.page(status=False)) == [
            (
                self.PAGE,
                3,
                SpecCheckName.NAVIGATION,
                'No status line. Write "**Status:**" below the title.',
            )
        ]

    def test_a_status_line_in_code_does_not_count(self, tmp_path: Path) -> None:
        text = self.page(status=False).replace("Text.", "```\n**Status:** x\n```")
        found = self.run(tmp_path, text)
        assert [item[3] for item in found] == ['No status line. Write "**Status:**" below the title.']

    def test_a_page_with_no_footer_is_reported_at_its_last_line(self, tmp_path: Path) -> None:
        text = self.page(footer=False)
        assert self.run(tmp_path, text) == [
            (
                self.PAGE,
                len(text.splitlines()),
                SpecCheckName.NAVIGATION,
                "No footer. End the page with a rule and a line that holds the up link.",
            )
        ]

    def test_an_empty_page_is_reported_at_line_1_and_does_not_end_the_check(self, tmp_path: Path) -> None:
        found = self.run(tmp_path, "")
        assert (self.PAGE, 1, SpecCheckName.NAVIGATION, 'No title. Write one "# " heading.') in [item for item in found]
        assert all(line >= 1 for _, line, _, _ in found)
        assert (
            self.PAGE,
            1,
            SpecCheckName.NAVIGATION,
            "No footer. End the page with a rule and a line that holds the up link.",
        ) in found

    def test_a_readme_needs_no_breadcrumb_and_no_footer(self, tmp_path: Path) -> None:
        assert self.run(tmp_path, self.page()) == []
        tree = self.build(tmp_path / "fresh", {self.README: "# Area\n\nProse.\n"})
        assert self.judge(tree) == []

    def test_a_page_absent_from_the_contents_is_reported_at_the_contents_line(self, tmp_path: Path) -> None:
        readme = "# Area\n\n## Contents\n\n| 📏 | nothing |\n"
        assert self.run(tmp_path, self.page(), readme) == [
            (self.README, 3, SpecCheckName.NAVIGATION, "BR-F4-08 is not in the Contents.")
        ]

    def test_a_page_linked_outside_the_contents_is_reported(self, tmp_path: Path) -> None:
        readme = "# Area\n\nSee [BR-F4-08](br-f4-08-rule.md).\n\n## Contents\n\n| 📏 | nothing |\n"
        assert self.run(tmp_path, self.page(), readme) == [
            (self.README, 5, SpecCheckName.NAVIGATION, "BR-F4-08 is not in the Contents.")
        ]

    def test_a_readme_with_no_contents_is_reported_at_line_1(self, tmp_path: Path) -> None:
        assert self.run(tmp_path, self.page(), "# Area\n\nProse.\n") == [
            (self.README, 1, SpecCheckName.NAVIGATION, "BR-F4-08 is not in the Contents.")
        ]

    def test_a_page_with_no_id_is_named_by_its_file_name(self, tmp_path: Path) -> None:
        files = {"area/notes.md": self.page(), self.README: "# Area\n\n## Contents\n\n| x |\n"}
        assert self.judge(self.build(tmp_path, files)) == [
            (self.README, 3, SpecCheckName.NAVIGATION, "notes.md is not in the Contents.")
        ]

    def test_a_folder_with_no_readme_is_reported_on_the_page(self, tmp_path: Path) -> None:
        tree = self.build(tmp_path, {self.PAGE: self.page()})
        assert self.judge(tree) == [
            (
                self.PAGE,
                1,
                SpecCheckName.NAVIGATION,
                "The folder has no README.md, so BR-F4-08 is in no Contents.",
            )
        ]
