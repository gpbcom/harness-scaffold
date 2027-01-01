from __future__ import annotations

# Standard library imports
import json
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.core.entry.text.text import TextEntry
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.model.module.adoption.importer.map.map import ImportMap
from hscaffold.module.adoption.importer.exception import SEImporterMapUnreadable
from hscaffold.module.adoption.importer.map.map import ImportMapFile


class TestMap:
    PAGE = "docs/specs/02-functional/f1-demo/business-rules/br-f1-04-login.md"

    def _map(self, source: ImportSource = ImportSource.BMAD) -> ImportMap:
        return ImportMap(
            source=source,
            aliases=[TextEntry(key="FR3", value="BR-F1-04")],
            pages=[TextEntry(key="BR-F1-04", value=self.PAGE)],
            changes=[ImportedChange(name="add-2fa", file="openspec/changes/add-2fa", added=["auth/Login"])],
        )

    def test_the_path_is_the_source_file_of_the_imports_folder(self, tmp_path: Path) -> None:
        path = ImportMapFile(tmp_path).path(ImportSource.OPENSPEC)

        assert path == tmp_path / ".hscaffold" / "imports" / "openspec.json"

    def test_reading_an_absent_file_gives_an_empty_map_of_that_source(self, tmp_path: Path) -> None:
        assert ImportMapFile(tmp_path).read(ImportSource.OPENSPEC) == ImportMap(source=ImportSource.OPENSPEC)

    def test_a_written_map_is_read_back_equal(self, tmp_path: Path) -> None:
        files = ImportMapFile(tmp_path)

        path = files.write(self._map())

        assert path == files.path(ImportSource.BMAD)
        assert files.read(ImportSource.BMAD) == self._map()

    def test_the_json_keys_are_kebab_case(self, tmp_path: Path) -> None:
        files = ImportMapFile(tmp_path)

        data = json.loads(files.write(self._map()).read_text(encoding="utf-8"))

        assert sorted(data) == ["aliases", "changes", "pages", "source"]
        assert data["source"] == "bmad"
        assert all("_" not in key for key in data)
        assert all("_" not in key for change in data["changes"] for key in change)

    def test_the_file_is_sorted_indented_json_ending_with_a_newline(self, tmp_path: Path) -> None:
        text = ImportMapFile(tmp_path).write(self._map()).read_text(encoding="utf-8")

        assert text.endswith("}\n")
        assert text == json.dumps(json.loads(text), indent=2, sort_keys=True, ensure_ascii=False) + "\n"

    def test_writing_the_same_map_twice_leaves_the_bytes_unchanged(self, tmp_path: Path) -> None:
        files = ImportMapFile(tmp_path)
        first = files.write(self._map()).read_bytes()

        second = files.write(self._map()).read_bytes()

        assert second == first

    @pytest.mark.parametrize(
        "content",
        [
            "not json",
            "[]",
            json.dumps({"source": "bmad", "unknown": 1}),
            json.dumps({"source": "bmad", "aliases": {"FR3": "BR-F1-04"}}),
            json.dumps({"source": "openspec"}),
        ],
        ids=["not-json", "not-an-object", "unknown-key", "alias-without-page", "another-source"],
    )
    def test_an_unreadable_file_is_refused(self, tmp_path: Path, content: str) -> None:
        files = ImportMapFile(tmp_path)
        path = files.path(ImportSource.BMAD)
        path.parent.mkdir(parents=True)
        path.write_text(content, encoding="utf-8")

        with pytest.raises(SEImporterMapUnreadable):
            files.read(ImportSource.BMAD)

    def test_a_file_that_is_not_utf_8_is_refused(self, tmp_path: Path) -> None:
        files = ImportMapFile(tmp_path)
        path = files.path(ImportSource.BMAD)
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xff\xfe\x00")

        with pytest.raises(SEImporterMapUnreadable):
            files.read(ImportSource.BMAD)
