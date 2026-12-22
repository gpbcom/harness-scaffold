from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Type

# Third-party imports
import pytest

# First-party imports
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.source.bmad.bmad import BmadReader
from hscaffold.module.adoption.importer.source.openspec.openspec import OpenSpecReader
from hscaffold.module.adoption.importer.source.source import ImportSourceReader
from tests.module.adoption.importer.source.helpers import write_bmad_project, write_openspec_project


class TestSource:
    def test_the_base_reader_cannot_be_instantiated(self) -> None:
        with pytest.raises(TypeError):
            ImportSourceReader()  # type: ignore[abstract]

    @pytest.mark.parametrize("reader_class", [BmadReader, OpenSpecReader])
    def test_each_reader_subclasses_the_base_reader(self, reader_class: Type[ImportSourceReader]) -> None:
        assert issubclass(reader_class, ImportSourceReader)

    def test_each_reader_names_its_source_and_folder(self) -> None:
        assert (BmadReader.SOURCE, BmadReader.FOLDER) == (ImportSource.BMAD, "docs")
        assert (OpenSpecReader.SOURCE, OpenSpecReader.FOLDER) == (ImportSource.OPENSPEC, "openspec")

    @pytest.mark.parametrize("reader_class", [BmadReader, OpenSpecReader])
    def test_the_folder_is_the_layout_folder_below_the_root(
        self, reader_class: Type[ImportSourceReader], tmp_path: Path
    ) -> None:
        assert reader_class().folder(tmp_path) == tmp_path / reader_class.FOLDER

    def test_the_bmad_reader_detects_a_bmad_project(self, tmp_path: Path) -> None:
        write_bmad_project(tmp_path)
        assert BmadReader().detect(tmp_path) is True
        assert OpenSpecReader().detect(tmp_path) is False

    def test_the_openspec_reader_detects_an_openspec_project(self, tmp_path: Path) -> None:
        write_openspec_project(tmp_path)
        assert OpenSpecReader().detect(tmp_path) is True
        assert BmadReader().detect(tmp_path) is False

    @pytest.mark.parametrize("reader_class", [BmadReader, OpenSpecReader])
    def test_an_empty_folder_is_detected_by_no_reader(
        self, reader_class: Type[ImportSourceReader], tmp_path: Path
    ) -> None:
        assert reader_class().detect(tmp_path) is False

    def test_a_docs_folder_without_a_prd_is_not_a_bmad_project(self, tmp_path: Path) -> None:
        (tmp_path / "docs").mkdir()
        assert BmadReader().detect(tmp_path) is False

    @pytest.mark.parametrize("marker", ["specs", "changes"])
    def test_an_openspec_specs_or_changes_folder_is_enough_to_detect_it(self, marker: str, tmp_path: Path) -> None:
        (tmp_path / "openspec" / marker).mkdir(parents=True)
        assert OpenSpecReader().detect(tmp_path) is True
