from __future__ import annotations

# Standard library imports
from pathlib import Path
from typing import Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.module.spec.change.exception import (
    SESpecChangeFormatOff,
    SESpecChangeNotMerged,
    SESpecChangeProposalExists,
    SESpecChangeProposalMissing,
)
from tests.module.spec.change.helpers import ChangeProject


class TestArchive:
    MERGED_AT = "2026-12-11"

    def _merged(self, project: ChangeProject) -> str:
        added, modified, removed = project.full_items()
        project.write_proposal(added, modified, removed, state="merged", merged_at=self.MERGED_AT)
        return project.proposal_path().read_text(encoding="utf-8")

    def test_a_merged_proposal_moves_to_its_archive_with_its_date_kept(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        text = self._merged(project)
        living = {name: data for name, data in project.snapshot().items() if name.startswith(project.SPECS)}

        code = project.archive().archive(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert not project.proposal_path().exists()
        archived = project.archive_path().read_text(encoding="utf-8")
        assert "- state: archived" in archived
        assert f"- merged-at: {self.MERGED_AT}" in archived
        assert archived == text.replace("- state: merged", "- state: archived", 1)
        assert {name: data for name, data in project.snapshot().items() if name.startswith(project.SPECS)} == living

    def test_the_path_of_the_archive_is_printed_relative_to_the_project_root(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        self._merged(project)

        project.archive().archive(project.TICKET)

        assert f"{project.ARCHIVE}/{project.TICKET}.md" in project.output()
        assert str(project.root) not in project.output()

    def test_a_second_run_is_refused_as_there_is_no_proposal_left(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        self._merged(project)
        project.archive().archive(project.TICKET)
        before = project.snapshot()

        with pytest.raises(SESpecChangeProposalMissing) as raised:
            project.archive().archive(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    def test_an_open_proposal_is_refused_and_stays_where_it_is(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        with pytest.raises(SESpecChangeNotMerged) as raised:
            project.archive().archive(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert project.snapshot() == before

    def test_an_archive_that_exists_with_another_text_is_refused(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        self._merged(project)
        project.write_proposal(
            modified={"BR-F4-01": project.modified_text()}, state="archived", merged_at="2026-01-01", archived=True
        )
        before = project.snapshot()

        with pytest.raises(SESpecChangeProposalExists):
            project.archive().archive(project.TICKET)

        assert project.snapshot() == before

    @pytest.mark.parametrize("change_format", [None, "in-place"])
    def test_a_project_not_on_delta_is_refused_naming_the_key(
        self, tmp_path: Path, change_format: Optional[str]
    ) -> None:
        project = ChangeProject(tmp_path, change_format)
        before = project.snapshot()

        with pytest.raises(SESpecChangeFormatOff) as raised:
            project.archive().archive(project.TICKET)

        assert project.KEY in raised.value.message
        assert project.snapshot() == before
