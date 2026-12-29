from __future__ import annotations

# Standard library imports
import os
import re
import sys
from pathlib import Path

# Third-party imports
import pytest

# First-party imports
from hscaffold.core.exception.enums import ExitCode
from hscaffold.core.file.text.exception import SETextFileUnwritable
from hscaffold.module.spec.change.exception import SESpecChangeNotOpen, SESpecChangeProposalMissing
from tests.module.spec.change.helpers import ChangeProject
from tests.module.spec.check.helpers import CheckProject


class TestRefusal:
    STALE = re.compile(
        r"^FAIL {2}(?P<page>\S+) {2}changed since the proposal was written\. "
        r"Its digest is now (?P<digest>sha256:[0-9a-f]+)\.$"
    )

    def _stale_project(self, tmp_path: Path) -> ChangeProject:
        project = ChangeProject(tmp_path)
        project.write_modifying_proposal()
        project.replace(CheckProject.RULE_ONE, "Filled in.", f"Filled in. {project.MEANWHILE_NOTE}")
        return project

    @pytest.mark.parametrize(
        ("answers", "interactive", "assume_yes"),
        [("n\n", True, False), ("y\n", True, False), ("y\n", True, True), ("", True, True), ("", False, False)],
    )
    def test_a_living_page_changed_after_the_proposal_stops_the_merge_and_is_named_with_its_digest(
        self, tmp_path: Path, answers: str, interactive: bool, assume_yes: bool
    ) -> None:
        project = self._stale_project(tmp_path)
        digest = project.digest(CheckProject.RULE_ONE)
        before = project.snapshot()

        code = project.merge(answers, interactive, assume_yes).merge(project.TICKET)

        assert code == ExitCode.FAILURE
        matches = [self.STALE.match(line) for line in project.problem_lines()]
        assert len(matches) == 1
        assert matches[0] is not None
        assert matches[0]["page"].endswith("br-f4-01-first-rule.md")
        assert matches[0]["digest"] == digest
        assert project.snapshot() == before

    @pytest.mark.parametrize(
        ("interactive", "assume_yes", "asked"), [(True, False, True), (True, True, False), (False, False, False)]
    )
    def test_the_question_on_both_versions_is_asked_on_a_terminal_and_never_with_assume_yes(
        self, tmp_path: Path, interactive: bool, assume_yes: bool, asked: bool
    ) -> None:
        project = self._stale_project(tmp_path)

        project.merge("n\n", interactive, assume_yes).merge(project.TICKET)

        assert ("Show both versions?" in project.output()) is asked

    def test_both_versions_are_shown_when_the_person_says_yes(self, tmp_path: Path) -> None:
        project = self._stale_project(tmp_path)
        before = project.snapshot()

        code = project.merge("y\n").merge(project.TICKET)

        assert code == ExitCode.FAILURE
        output = project.output()
        assert project.MEANWHILE_NOTE in output
        assert project.MODIFIED_NOTE in output
        assert project.snapshot() == before

    def test_both_versions_are_not_shown_when_the_person_says_no(self, tmp_path: Path) -> None:
        project = self._stale_project(tmp_path)

        project.merge("n\n").merge(project.TICKET)

        assert project.MEANWHILE_NOTE not in project.output()
        assert project.MODIFIED_NOTE not in project.output()

    def test_setting_the_base_row_to_the_printed_digest_lets_the_merge_go_on(self, tmp_path: Path) -> None:
        project = self._stale_project(tmp_path)
        project.merge("", assume_yes=True).merge(project.TICKET)
        printed = next(self.STALE.match(line) for line in project.problem_lines())
        assert printed is not None

        project.set_base("BR-F4-01", printed["digest"])
        code = project.merge("", assume_yes=True).merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.MODIFIED_NOTE in project.body(CheckProject.RULE_ONE)
        assert project.MEANWHILE_NOTE not in project.read(CheckProject.RULE_ONE)
        assert project.archive_path().is_file()

    def test_no_terminal_and_no_assume_yes_prints_the_preview_names_the_option_and_writes_nothing(
        self, tmp_path: Path
    ) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        code = project.merge("y\n", interactive=False).merge(project.TICKET)

        assert code == ExitCode.FAILURE
        output = project.output()
        assert f"{project.SPECS}/{CheckProject.RULE_ONE}" in output
        assert f"{project.SPECS}/{project.ADDED_PAGE}" in output
        assert "--yes" in output
        assert project.snapshot() == before

    def test_no_terminal_with_assume_yes_merges(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()

        code = project.merge("", interactive=False, assume_yes=True).merge(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.archive_path().is_file()

    @pytest.mark.skipif(
        sys.platform == "win32" or os.geteuid() == 0, reason="File modes do not bind on Windows or for the superuser."
    )
    def test_a_page_that_cannot_be_written_leaves_every_page_as_it_was_and_the_proposal_open(
        self, tmp_path: Path
    ) -> None:
        project = ChangeProject(tmp_path)
        project.write_modifying_proposal()
        before = project.snapshot()
        folder = project.path(CheckProject.RULES)
        page = project.path(CheckProject.RULE_ONE)
        folder.chmod(0o555)
        page.chmod(0o444)
        try:
            with pytest.raises(SETextFileUnwritable) as raised:
                project.merge("", assume_yes=True).merge(project.TICKET)
        finally:
            folder.chmod(0o755)
            page.chmod(0o644)

        assert "br-f4-01-first-rule.md" in raised.value.message
        assert project.snapshot() == before
        assert project.proposal_path().is_file()
        assert not project.archive_path().exists()

    def test_a_proposal_that_fails_the_check_is_not_merged(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        broken = project.body(CheckProject.RULE_ONE).replace("## Why\n\nFilled in.\n", "", 1)
        project.write_proposal(modified={"BR-F4-01": broken})
        before = project.snapshot()

        code = project.merge("", assume_yes=True).merge(project.TICKET)

        assert code == ExitCode.FAILURE
        assert any(line.startswith("FAIL  ") for line in project.output().splitlines())
        assert project.snapshot() == before

    def test_a_proposal_with_an_unknown_id_is_not_merged(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(removed={"BR-F4-99": project.REASON})
        before = project.snapshot()

        code = project.merge("", assume_yes=True).merge(project.TICKET)

        assert code == ExitCode.FAILURE
        assert project.snapshot() == before

    def test_a_proposal_already_merged_is_refused(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(modified={"BR-F4-01": project.modified_text()}, state="merged", merged_at="2026-12-11")
        before = project.snapshot()

        with pytest.raises(SESpecChangeNotOpen):
            project.merge("", assume_yes=True).merge(project.TICKET)

        assert project.snapshot() == before

    def test_a_proposal_already_archived_is_refused_as_missing(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(
            modified={"BR-F4-01": project.modified_text()}, state="archived", merged_at="2026-12-11", archived=True
        )

        with pytest.raises(SESpecChangeProposalMissing):
            project.merge("", assume_yes=True).merge(project.TICKET)
