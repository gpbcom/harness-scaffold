from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.importer.change.change import ImportedChange
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.exception import SEImporterLayoutUnknown, SEImporterSpecsMissing
from hscaffold.module.adoption.importer.map.map import ImportMapFile
from tests.module.adoption.importer.importer.helpers import ImportProject


class TestChange:
    def test_criterion_8_an_openspec_change_is_kept_in_the_map_as_a_delta(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.openspec_sample()

        project.importer(source, answers="y\n").import_source()

        assert ImportMapFile(project.root).read(source).changes == [
            ImportedChange(
                name="add-2fa",
                file=ImportProject.CHANGE,
                added=["auth/Two factor code"],
                modified=["auth/User login"],
                removed=["auth/Session expiry"],
            )
        ]

    def test_criterion_8_the_report_lists_the_change_and_says_it_needs_its_roadmap_ticket(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.openspec_sample()

        project.importer(source, answers="y\n").import_source()

        output = project.output()
        assert "add-2fa" in output
        assert "roadmap ticket" in output
        assert "spec change" in output

    def test_a_change_alone_is_written_to_the_map_when_no_page_changes(self, tmp_path: Path) -> None:
        project = ImportProject(tmp_path)
        source = project.openspec_sample()
        project.importer(source, answers="y\n").import_source()
        project.put(
            "openspec/changes/drop-it/specs/auth/spec.md", "## REMOVED Requirements\n\n### Requirement: User login\n"
        )

        code = project.importer(source, answers="y\n").import_source()

        names = [change.name for change in ImportMapFile(project.root).read(source).changes]
        assert code == ExitCode.SUCCESS
        assert names == ["add-2fa", "drop-it"]

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_an_unknown_layout_is_refused_as_a_usage_error_and_writes_nothing(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SEImporterLayoutUnknown) as raised:
            project.importer(source, answers="y\n").import_source()

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_a_project_without_harness_yaml_is_refused_and_nothing_is_written(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)
        (project.root / "harness.yaml").unlink()
        before = project.snapshot()

        with pytest.raises(SEImporterSpecsMissing) as raised:
            project.importer(source, answers="y\n").import_source()

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert project.snapshot() == before

    @pytest.mark.parametrize("source", [ImportSource.BMAD, ImportSource.OPENSPEC])
    def test_a_project_without_its_specifications_folder_is_refused_and_nothing_is_written(
        self, tmp_path: Path, source: ImportSource
    ) -> None:
        project = ImportProject(tmp_path)
        project.sample(source)
        for path in sorted(project.docs.rglob("*"), reverse=True):
            path.unlink() if path.is_file() else path.rmdir()
        project.docs.rmdir()
        before = project.snapshot()

        with pytest.raises(SEImporterSpecsMissing):
            project.importer(source, answers="y\n").import_source()

        assert project.snapshot() == before
