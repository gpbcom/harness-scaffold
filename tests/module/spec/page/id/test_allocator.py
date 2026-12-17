from __future__ import annotations

from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.spec.id.id import SpecId
from hscaffold.model.module.spec.kind.enums import SpecOwnerKind
from hscaffold.model.module.spec.kind.kind import SpecKind
from hscaffold.module.spec.page.id.id import SpecIdAllocator

BR = SpecKind(
    code="br",
    prefix="BR",
    template="business-rule",
    icon="📏",
    section="02-functional",
    folder="business-rules",
    owner=SpecOwnerKind.FUNCTIONAL,
)
D = SpecKind(
    code="d",
    prefix="D",
    template="decision",
    icon="📜",
    section="06-decisions",
    folder=None,
    owner=SpecOwnerKind.NONE,
    digits=1,
)


class TestAllocator:
    @staticmethod
    def pages(folder: Path, names: List[str]) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        for name in names:
            path = folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("x\n", encoding="utf-8")

    @staticmethod
    def seven(folder: Path) -> None:
        TestAllocator.pages(folder, [f"br-f4-0{n}-x.md" for n in range(1, 8)])

    @pytest.mark.parametrize(
        ("text", "kind", "owner", "expected"),
        [
            ("BR-F4-07", BR, "F4", "BR-F4-07"),
            ("br-f4-07-x.md", BR, "F4", "BR-F4-07"),
            ("BR-F5-07", BR, "F4", None),
            ("UC-F4-07", BR, "F4", None),
            ("BR-F4-071x", BR, "F4", None),
            ("D25", D, None, "D25"),
            ("d25-x.md", D, None, "D25"),
            ("nothing", D, None, None),
        ],
    )
    def test_parse(self, text: str, kind: SpecKind, owner: Optional[str], expected: Optional[str]) -> None:
        found = SpecIdAllocator().parse(text, kind, owner)
        assert (found.text if found else None) == expected

    def test_parse_gives_the_number_and_the_kind_digits(self) -> None:
        found = SpecIdAllocator().parse("BR-F4-07", BR, "F4")
        assert isinstance(found, SpecId)
        assert found.number == 7
        assert found.digits == 2

    def test_pages_one_to_seven_give_eight(self, tmp_path: Path) -> None:
        self.seven(tmp_path)
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-08"

    def test_a_deleted_page_does_not_lower_the_next_id(self, tmp_path: Path) -> None:
        self.seven(tmp_path)
        (tmp_path / "br-f4-03-x.md").unlink()
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-08"

    def test_an_id_in_the_record_counts_without_its_page(self, tmp_path: Path) -> None:
        self.seven(tmp_path)
        (tmp_path / "ids.md").write_text("# IDs\n\n- BR-F4-09\n", encoding="utf-8")
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-10"

    def test_an_id_written_only_in_the_readme_counts(self, tmp_path: Path) -> None:
        self.seven(tmp_path)
        (tmp_path / "README.md").write_text("See BR-F4-12 and BR-F5-30.\n", encoding="utf-8")
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-13"

    def test_pages_of_another_owner_are_ignored(self, tmp_path: Path) -> None:
        self.pages(tmp_path, ["br-f4-01-x.md", "br-f5-20-x.md"])
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-02"

    def test_a_decision_in_a_sub_folder_counts(self, tmp_path: Path) -> None:
        self.pages(tmp_path, ["product/d25-x.md", "d3-y.md"])
        assert SpecIdAllocator().next_id(D, None, tmp_path).text == "D26"

    def test_an_empty_folder_gives_the_first_id(self, tmp_path: Path) -> None:
        assert SpecIdAllocator().next_id(BR, "F4", tmp_path).text == "BR-F4-01"

    def test_next_id_writes_no_file(self, tmp_path: Path) -> None:
        self.seven(tmp_path)
        before = sorted(path.name for path in tmp_path.rglob("*"))
        SpecIdAllocator().next_id(BR, "F4", tmp_path)
        assert sorted(path.name for path in tmp_path.rglob("*")) == before
