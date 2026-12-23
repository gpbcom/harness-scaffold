from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.spec.tree.document.document import SpecDocument
from hscaffold.module.spec.tree.tree import SpecTree
from hscaffold.module.spec.usage.name.name import PageName


class TestPageName:
    ENTITY = "02-functional/f04-x/data/e-f4-01-customer-order.md"
    PERSONA = "01-users/personas/u01-buyer.md"

    def _page(self, folder: Path, relative: str, text: str) -> SpecDocument:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return SpecTree(folder).add(path)

    @pytest.mark.parametrize(
        ("relative", "title", "expected"),
        [
            (ENTITY, "# 🗃️ E-F4-01 Customer", "Customer"),
            (ENTITY, "# E-F4-01 Customer order", "Customer order"),
            (ENTITY, "# 🗃️ Customer", "Customer"),
            (PERSONA, "# 🧑 U01 Buyer", "Buyer"),
        ],
        ids=["icon-and-id", "id-only", "icon-only", "persona"],
    )
    def test_the_name_is_the_title_without_its_icon_and_id(
        self, tmp_path: Path, relative: str, title: str, expected: str
    ) -> None:
        document = self._page(tmp_path, relative, f"{title}\n")
        assert PageName(SpecTree(tmp_path)).of(document) == expected

    def test_a_page_without_a_title_is_named_after_its_file(self, tmp_path: Path) -> None:
        document = self._page(tmp_path, self.ENTITY, "No title here.\n")
        assert PageName(SpecTree(tmp_path)).of(document) == "customer order"

    @pytest.mark.parametrize("text", ["Customer", "customers", "Customer's", "CUSTOMERS."])
    def test_case_plural_and_punctuation_are_set_aside_in_the_key(self, tmp_path: Path, text: str) -> None:
        names = PageName(SpecTree(tmp_path))
        assert names.key(text) == names.key("Customer")

    def test_two_different_names_have_different_keys(self, tmp_path: Path) -> None:
        names = PageName(SpecTree(tmp_path))
        assert names.key("Customer") != names.key("Client")
