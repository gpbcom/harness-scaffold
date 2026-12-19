from __future__ import annotations

# Standard library imports
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from tests.module.spec.change.helpers import ChangeProject
from tests.module.spec.check.helpers import CheckProject


class TestMerge:
    @pytest.mark.parametrize(("answers", "assume_yes"), [("y\n", False), ("", True)])
    def test_a_confirmed_merge_makes_the_pages_equal_to_the_proposal_and_archives_it(
        self, tmp_path: Path, answers: str, assume_yes: bool
    ) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        added, modified, _ = project.full_items()

        code = project.merge(answers, assume_yes=assume_yes).merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.body(CheckProject.RULE_ONE) == modified["BR-F4-01"].strip()
        assert project.path(project.ADDED_PAGE).is_file()
        assert project.body(project.ADDED_PAGE) == added[project.ADDED_ID].strip()
        withdrawn = project.read(CheckProject.RULE_TWO)
        assert "**Status:** 🚫" in withdrawn
        assert project.spec_check() == (ExitCode.SUCCESS, "")

    @pytest.mark.parametrize(("answers", "assume_yes"), [("y\n", False), ("", True)])
    def test_a_merged_proposal_is_only_at_its_archive_path_as_archived_with_todays_date(
        self, tmp_path: Path, answers: str, assume_yes: bool
    ) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()

        project.merge(answers, assume_yes=assume_yes).merge(project.TICKET)

        assert not project.proposal_path().exists()
        archived = project.archive_path().read_text(encoding="utf-8")
        assert "- state: archived" in archived
        assert f"- merged-at: {project.today()}" in archived
        assert "- state: open" not in archived

    def test_the_removed_page_stays_with_its_row_marked_withdrawn(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()

        project.merge("", assume_yes=True).merge(project.TICKET)

        assert project.path(CheckProject.RULE_TWO).is_file()
        readme = project.read(f"{CheckProject.RULES}/README.md")
        row = next(line for line in readme.splitlines() if "BR-F4-02" in line)
        assert row.endswith("| 🚫 |")
        assert project.ADDED_ID in readme

    def test_a_dry_run_prints_the_preview_writes_nothing_and_exits_0(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        code = project.merge("", assume_yes=False, dry_run=True).merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        output = project.output()
        for relative in (project.ADDED_PAGE, CheckProject.RULE_ONE, CheckProject.RULE_TWO):
            assert f"{project.SPECS}/{relative}" in output
        assert project.snapshot() == before

    def test_a_declined_merge_prints_the_preview_writes_nothing_and_exits_0(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        code = project.merge("n\n").merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        output = project.output()
        assert f"{project.SPECS}/{CheckProject.RULE_ONE}" in output
        assert "Nothing written." in output
        assert project.snapshot() == before

    def test_assume_yes_never_asks_for_a_confirmation(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_modifying_proposal()

        code = project.merge("n\n", assume_yes=True).merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert "Nothing written." not in project.output()
        assert project.MODIFIED_NOTE in project.read(CheckProject.RULE_ONE)
