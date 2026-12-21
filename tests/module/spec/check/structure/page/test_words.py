from __future__ import annotations

from pathlib import Path
from typing import Dict, List

import pytest

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.model.module.spec.check.finding.finding import SpecFinding
from hscaffold.module.spec.check.structure.page.flowchart import SpecFlowchartCheck
from hscaffold.module.spec.check.structure.page.navigation import SpecNavigationCheck
from hscaffold.module.spec.check.structure.page.section import SpecSectionCheck
from hscaffold.module.spec.tree.tree import SpecTree


class TestSectionWords:
    UC = "uc-f4-01-create.md"
    PLAIN = ["## Summary", "## Preconditions", "## Main flow"]
    ICONED = ["## 📝 Summary", "## ✅ Preconditions", "## 🔀 Main flow"]
    FENCE = "```"
    FLOW = f"{FENCE}mermaid\nflowchart TD\n  a --> b\n{FENCE}\n"
    SEQUENCE = f"{FENCE}mermaid\nsequenceDiagram\n  A->>B: call\n{FENCE}\n"

    def _tree(self, folder: Path, pages: Dict[str, str]) -> SpecTree:
        for name, text in pages.items():
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8")
        tree = SpecTree(folder)
        for path in tree.paths():
            tree.add(path)
        return tree

    def _page(self, headings: List[str]) -> str:
        return "# Title\n\n" + "".join(f"{heading}\n\nText.\n\n" for heading in headings)

    def _sections(self, folder: Path, template: List[str], page: str) -> List[SpecFinding]:
        return SpecSectionCheck({"uc": template}).check(self._tree(folder, {self.UC: page}))

    def _finding(self, line: int, message: str) -> SpecFinding:
        return SpecFinding(page=self.UC, line=line, check=SpecCheckName.SECTIONS, message=message)

    @pytest.mark.parametrize(
        ("template", "headings"),
        [(PLAIN, ICONED), (ICONED, PLAIN), (ICONED, ICONED)],
        ids=["icons-on-the-page", "icons-in-the-template", "icons-on-both"],
    )
    def test_icons_on_one_side_only_give_no_finding(
        self, tmp_path: Path, template: List[str], headings: List[str]
    ) -> None:
        assert self._sections(tmp_path, template, self._page(headings)) == []

    def test_different_icons_on_the_same_words_give_no_finding(self, tmp_path: Path) -> None:
        page = self._page(["## ⭐ Summary", "## ⭐ Preconditions", "## Main flow"])
        assert self._sections(tmp_path, self.ICONED, page) == []

    def test_a_missing_section_is_judged_on_the_words(self, tmp_path: Path) -> None:
        page = self._page(["## 📝 Summary", "## 🔀 Main flow"])
        assert self._sections(tmp_path, self.PLAIN, page) == [
            self._finding(1, '"## Preconditions" is missing. Add it in the order of the template.')
        ]

    def test_a_repeated_section_is_judged_on_the_words(self, tmp_path: Path) -> None:
        page = self._page(["## Summary", "## 📝 Summary", "## Preconditions", "## Main flow"])
        findings = self._sections(tmp_path, self.PLAIN, page)
        assert [(item.line, item.message) for item in findings] == [(7, '"## 📝 Summary" appears twice. Keep one.')]

    def test_an_added_section_is_judged_on_the_words(self, tmp_path: Path) -> None:
        page = self._page([*self.ICONED, "## 🗒️ Notes"])
        findings = self._sections(tmp_path, self.PLAIN, page)
        assert [item.message for item in findings] == [
            '"## 🗒️ Notes" is not in the template. Remove it, or add it to the template.'
        ]

    def test_a_misplaced_section_is_judged_on_the_words(self, tmp_path: Path) -> None:
        page = self._page(["## 📝 Summary", "## 🔀 Main flow", "## ✅ Preconditions"])
        findings = self._sections(tmp_path, self.PLAIN, page)
        assert [item.message for item in findings] == [
            '"## ✅ Preconditions" is out of order. Put it before "## 🔀 Main flow".'
        ]

    def test_a_blank_section_with_an_icon_is_reported_at_its_heading(self, tmp_path: Path) -> None:
        page = "# Title\n\n## 📝 Summary\n\n## Preconditions\n\nNone: x.\n\n## Main flow\n\nGo.\n"
        findings = self._sections(tmp_path, self.PLAIN, page)
        assert [(item.line, item.message) for item in findings] == [
            (3, '"## 📝 Summary" is blank. Write it, or "None" with a reason.')
        ]

    @pytest.mark.parametrize(
        ("flow", "sequence"),
        [
            ("## Flowchart", "## Sequence diagram"),
            ("## 🔀 Flowchart", "## 🎬 Sequence diagram"),
            ("## 🔀 Flowchart", "## Sequence diagram"),
        ],
        ids=["plain", "icons", "mixed"],
    )
    def test_the_diagrams_are_found_under_headings_with_or_without_icons(
        self, tmp_path: Path, flow: str, sequence: str
    ) -> None:
        page = f"# Title\n\n{flow}\n\n{self.FLOW}\n{sequence}\n\n{self.SEQUENCE}"
        assert SpecFlowchartCheck().check(self._tree(tmp_path, {self.UC: page})) == []

    def test_a_missing_diagram_under_an_iconed_heading_is_reported_there_with_the_plain_words(
        self, tmp_path: Path
    ) -> None:
        page = f"# Title\n\n## 🔀 Flowchart\n\nNone\n\n## 🎬 Sequence diagram\n\n{self.SEQUENCE}"
        findings = SpecFlowchartCheck().check(self._tree(tmp_path, {self.UC: page}))
        assert [(item.line, item.message.split(" Every")[0]) for item in findings] == [
            (3, 'No mermaid flowchart under "## Flowchart".')
        ]

    def test_the_contents_section_of_a_readme_is_found_by_its_words(self, tmp_path: Path) -> None:
        page = "area/br-f4-08-rule.md"
        text = (
            "🏠 [Home](../README.md) › BR-F4-08\n\n# 📏 BR-F4-08 Rule\n\n**Status:** 🔄 proposed\n\n"
            "## Statement\n\nText.\n\n---\n\n[⬆️ Up](README.md)\n"
        )
        readme = "# Area\n\n## 🗂️ Contents\n\n| 📏 | [BR-F4-08](br-f4-08-rule.md) | Rule | 🔄 |\n"
        tree = self._tree(tmp_path, {page: text, "area/README.md": readme})
        assert SpecNavigationCheck().check(tree) == []
