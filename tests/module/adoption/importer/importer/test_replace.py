from __future__ import annotations

import re
from pathlib import Path
from typing import Tuple

import pytest

from hscaffold.core.exception.enums import ExitCode
from hscaffold.model.module.adoption.importer.enums import ImportSource
from hscaffold.module.adoption.importer.importer import SourceImport
from tests.module.adoption.importer.importer.helpers import ImportProject


class TestReplace:
    SOURCE_ID = "FR1"

    def _imported_then_edited(self, tmp_path: Path) -> Tuple[ImportProject, Path, bytes, bytes]:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()
        project.importer(source, answers="y\n").import_source()
        _, page = project.page_of(source, self.SOURCE_ID)
        generated = page.read_bytes()
        page.write_text(
            page.read_text(encoding="utf-8").replace("address. (Proposed)", "badge. (Proposed)"),
            encoding="utf-8",
        )
        return project, page, generated, page.read_bytes()

    def test_criterion_4_an_edited_page_is_backed_up_then_replaced_after_its_own_yes(self, tmp_path: Path) -> None:
        project, page, generated, edited = self._imported_then_edited(tmp_path)

        code = project.importer(ImportSource.BMAD, answers="y\ny\n").import_source()

        relative = page.relative_to(project.root).as_posix()
        saved = project.backed_up()
        assert code == ExitCode.SUCCESS
        assert len(saved) == 1
        stamp, *kept = saved[0].relative_to(project.backups).parts
        assert re.match(ImportProject.STAMP_PATTERN, stamp)
        assert kept == relative.split("/")
        assert saved[0].read_bytes() == edited
        assert page.read_bytes() == generated

    def test_criterion_4_the_question_names_the_page_it_asks_about(self, tmp_path: Path) -> None:
        project, page, _, _ = self._imported_then_edited(tmp_path)

        project.importer(ImportSource.BMAD, answers="y\ny\n").import_source()

        relative = page.relative_to(project.root).as_posix()
        assert SourceImport.REPLACE_QUESTION.format(path=relative) in project.output()

    def test_criterion_4_on_no_the_edited_page_stays_byte_identical_and_nothing_is_saved(self, tmp_path: Path) -> None:
        project, page, _, edited = self._imported_then_edited(tmp_path)

        code = project.importer(ImportSource.BMAD, answers="y\nn\n").import_source()

        assert code == ExitCode.SUCCESS
        assert page.read_bytes() == edited
        assert project.backed_up() == []

    @pytest.mark.parametrize("answers", ["n\n", "\n"])
    def test_an_import_declined_as_a_whole_writes_nothing_and_exits_zero(self, tmp_path: Path, answers: str) -> None:
        project = ImportProject(tmp_path)
        source = project.bmad_sample()
        before = project.snapshot()

        code = project.importer(source, answers=answers).import_source()

        assert code == ExitCode.SUCCESS
        assert project.snapshot() == before
        assert "Nothing written." in project.output()
