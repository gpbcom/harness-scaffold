from __future__ import annotations

from pathlib import Path
from typing import Dict

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.map.map import ImportMapFile
from tests.module.adoption.importer.importer.helpers import ImportProject


class TestCreate:
    PAGES: Dict[ImportSource, Dict[str, str]] = {
        ImportSource.BMAD: {"FR1": "BR-F4-03", "FR2": "BR-F4-04", "NFR1": "REQ-T01-02"},
        ImportSource.OPENSPEC: {"auth/User login": "BR-F4-03"},
    }

    def _import(self, project: ImportProject, source: ImportSource) -> ExitCode:
        return project.importer(source, answers="y\n").import_source()

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_criterion_1_each_importable_item_becomes_a_proposed_page_with_its_next_free_id(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)

        code = self._import(project, source)

        assert code == ExitCode.SUCCESS
        for source_id, expected in self.PAGES[source].items():
            page_id, path = project.page_of(source, source_id)
            text = path.read_text(encoding="utf-8")
            heading = next(line for line in text.splitlines() if line.startswith("# "))
            assert page_id == expected
            assert expected in heading
            assert "(Proposed)" in text

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_criterion_1_the_pages_written_pass_the_specification_check(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)
        baseline_code, _ = project.run()

        self._import(project, source)
        code, output = project.run()

        assert baseline_code == ExitCode.SUCCESS
        assert code == ExitCode.SUCCESS
        assert "FAIL" not in output

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_criterion_2_each_source_id_is_an_alias_of_the_page_that_took_it(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)

        self._import(project, source)

        import_map = ImportMapFile(project.root).read(source)
        assert (project.root / ".hscaffold" / "imports" / f"{source.value}.json").is_file()
        for source_id, expected in self.PAGES[source].items():
            assert import_map.page_of(source_id) == expected
            assert (project.root / {entry.key: entry.value for entry in import_map.pages}[expected]).is_file()

    def test_a_source_id_that_was_not_imported_has_no_page(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()

        self._import(project, source)

        assert ImportMapFile(project.root).read(source).page_of("brief") is None

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_criterion_3_every_file_of_the_sample_is_byte_identical_after_the_import(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)
        before = project.source_bytes()

        self._import(project, source)

        assert before
        assert project.source_bytes() == before

    def test_criterion_6_a_finding_of_the_imported_pages_is_a_question_and_the_exit_code_stays_success(
        self, tmp_path: Path
    ) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample(ImportProject.CONTRADICTING_PRD_TEXT)

        code = project.importer(source, interactive=False, assume_yes=True).import_source()

        assert code == ExitCode.SUCCESS
        assert "WARN  contradiction" in project.output()

    def test_the_items_not_imported_are_listed_with_their_file_line_and_reason(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()
        epic_line = project.line_in(ImportProject.PRD, "## Epic 1")

        self._import(project, source)

        output = project.output()
        assert ImportProject.PRD in output
        assert str(epic_line) in output
        assert ImportProject.BRIEF in output
        assert ImportProject.ARCHITECTURE in output
        assert ImportProject.STORY in output
        assert "A roadmap row is not a page of the specifications." in output
        assert "An agent is needed to split the architecture into technical pages and decisions." in output

    def test_a_requirement_with_no_text_is_listed_as_not_imported_with_its_reason(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.openspec_sample()

        self._import(project, source)

        output = project.output()
        assert ImportProject.SPEC in output
        assert "The requirement states no text." in output
        assert ImportMapFile(project.root).read(source).page_of("auth/Session expiry") is None
