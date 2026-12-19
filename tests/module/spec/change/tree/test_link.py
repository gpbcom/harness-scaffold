from __future__ import annotations

from pathlib import Path
from typing import List, Tuple

from hscaffold.model.module.spec.check.enums import SpecCheckName
from hscaffold.module.spec.change.tree.tree import SpecChangeTree
from hscaffold.module.spec.check.structure.reference.link import SpecLinkCheck


class TestLink:
    PAGE = "area/br-f4-01-rule.md"

    def judge(self, root: Path, body: str) -> List[Tuple[str, int, SpecCheckName, str]]:
        folder = root / "specs"
        page = folder / self.PAGE
        page.parent.mkdir(parents=True)
        page.write_text(f"# Page\n\n{body}\n", encoding="utf-8")
        added = folder / "area" / "br-f4-02-added.md"
        tree = SpecChangeTree(folder, {added: "# Added\n\n## Real Part\n"})
        for path in tree.paths():
            tree.add(path)
        assert not added.exists()
        return [(f.page, f.line, f.check, f.message) for f in SpecLinkCheck().check(tree)]

    def test_a_link_to_an_added_page_that_is_not_on_disk_gives_no_finding(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](br-f4-02-added.md)") == []

    def test_a_link_to_a_known_anchor_of_an_added_page_gives_no_finding(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](br-f4-02-added.md#real-part)") == []

    def test_a_link_to_an_unknown_anchor_of_an_added_page_gives_one_finding(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](br-f4-02-added.md#nope)") == [
            (self.PAGE, 3, SpecCheckName.LINKS, "The anchor #nope of br-f4-02-added.md does not exist.")
        ]

    def test_a_link_to_a_page_in_neither_place_still_gives_one_finding(self, tmp_path: Path) -> None:
        assert self.judge(tmp_path, "[x](br-f4-09-missing.md)") == [
            (self.PAGE, 3, SpecCheckName.LINKS, "br-f4-09-missing.md does not exist.")
        ]
