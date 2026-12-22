from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.map.map import ImportMapFile
from tests.module.adoption.importer.importer.helpers import ImportProject


class TestRerun:
    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_criterion_7_a_second_import_creates_no_page_changes_no_byte_and_succeeds(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)
        project.importer(source, answers="y\n").import_source()
        before = project.snapshot()
        pages = ImportMapFile(project.root).read(source).pages

        code = project.importer(source, interactive=False).import_source()

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert ImportMapFile(project.root).read(source).pages == pages

    def test_a_second_import_asks_nothing(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()
        project.importer(source, answers="y\n").import_source()

        project.importer(source, answers="").import_source()

        assert "write the imported pages?" not in project.output()

    def test_with_no_terminal_and_no_yes_the_preview_is_printed_nothing_is_written_and_it_fails(
        self, tmp_path: Path
    ) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()
        before = project.snapshot()

        code = project.importer(source, interactive=False).import_source()

        output = project.output()
        assert code == ExitCode.FAILURE
        assert project.snapshot() == before
        assert "FR1" in output
        line = "Nothing written: no terminal to confirm. "
        line += "Run hscaffold adopt --from bmad in a terminal to write the changes."
        assert line in output
        assert "--yes" not in output

    def test_with_assume_yes_and_no_terminal_the_pages_are_written(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()

        code = project.importer(source, interactive=False, assume_yes=True).import_source()

        assert code == ExitCode.SUCCESS
        assert ImportMapFile(project.root).read(source).page_of("FR1") == "BR-F4-03"
