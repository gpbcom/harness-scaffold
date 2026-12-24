from __future__ import annotations

from pathlib import Path
from typing import List, Set

import pytest

from hscaffold.model.module.qa.scenario.text.text import SpecText
from hscaffold.module.qa.scenario.exception import SEScenarioSpecUnreadable
from hscaffold.module.qa.scenario.source.source import SpecSource
from hscaffold.module.spec.page.kind.kind import SpecKindCatalog
from hscaffold.module.spec.tree.tree import SpecTree


class TestSpecSource:
    def _write(self, folder: Path, relative: str, text: str) -> Path:
        path = folder / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
        return path

    def _folder(self, tmp_path: Path) -> Path:
        self._write(tmp_path, "use-cases/uc-f1-04-close-an-order.md", "# Close an order\nThe order is closed.")
        self._write(tmp_path, "business-rules/br-f1-02-a-closed-order-is-frozen.md", "# Frozen\nNo edit.")
        self._write(tmp_path, "README.md", "# Readme")
        return tmp_path

    def test_the_kinds_of_the_pages_exist_in_the_spec_kind_catalogue(self) -> None:
        folders: List[str] = [str(kind.folder) for kind in SpecKindCatalog().kinds()]
        assert "use-cases" in folders
        assert "business-rules" in folders

    def test_known_ids_lists_the_ids_sorted(self, tmp_path: Path) -> None:
        source = SpecSource(self._folder(tmp_path))
        assert source.known_ids() == ["BR-F1-02", "UC-F1-04"]

    def test_the_ids_are_those_the_spec_tree_reads(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path)
        tree = SpecTree(folder)
        for path in tree.paths():
            tree.add(path)
        found: Set[str] = set()
        for page in tree.pages():
            spec_id = tree.id_of(page)
            if spec_id:
                found.add(spec_id)
        expected = sorted(found)
        assert SpecSource(folder).known_ids() == expected

    def test_texts_gives_each_asked_id_the_text_of_its_page(self, tmp_path: Path) -> None:
        source = SpecSource(self._folder(tmp_path))
        assert source.texts(["UC-F1-04"]) == [
            SpecText(spec_id="UC-F1-04", text="# Close an order\nThe order is closed.")
        ]

    def test_texts_leaves_out_an_id_with_no_page(self, tmp_path: Path) -> None:
        source = SpecSource(self._folder(tmp_path))
        found = source.texts(["BR-F1-02", "UC-F9-99"])
        assert found == [SpecText(spec_id="BR-F1-02", text="# Frozen\nNo edit.")]

    def test_texts_follows_the_order_of_the_asked_ids(self, tmp_path: Path) -> None:
        source = SpecSource(self._folder(tmp_path))
        found = source.texts(["UC-F1-04", "BR-F1-02"])
        assert [item.spec_id for item in found] == ["UC-F1-04", "BR-F1-02"]

    def test_texts_of_no_id_is_empty(self, tmp_path: Path) -> None:
        assert SpecSource(self._folder(tmp_path)).texts([]) == []

    def test_a_missing_folder_is_unreadable(self, tmp_path: Path) -> None:
        source = SpecSource(tmp_path / "nowhere")
        with pytest.raises(SEScenarioSpecUnreadable):
            source.known_ids()
        with pytest.raises(SEScenarioSpecUnreadable):
            source.texts(["UC-F1-04"])

    def test_a_file_in_place_of_the_folder_is_unreadable(self, tmp_path: Path) -> None:
        path = self._write(tmp_path, "file.md", "# T")
        with pytest.raises(SEScenarioSpecUnreadable):
            SpecSource(path).known_ids()

    def test_a_page_that_cannot_be_read_is_unreadable(self, tmp_path: Path) -> None:
        folder = self._folder(tmp_path)
        (folder / "use-cases" / "uc-f1-05-broken.md").write_bytes(b"# T\n\xff\xfe broken")
        with pytest.raises(SEScenarioSpecUnreadable) as raised:
            SpecSource(folder).known_ids()
        assert raised.value.__cause__ is not None
