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
    SESpecChangeProposalExists,
    SESpecChangeTicketInvalid,
)
from hscaffold.module.ticket.exception import SETicketUnknown
from tests.module.spec.change.helpers import ChangeProject


class TestCreation:
    @pytest.mark.parametrize("change_format", [None, "in-place"])
    def test_a_project_not_on_delta_is_refused_naming_the_key_and_nothing_is_written(
        self, tmp_path: Path, change_format: Optional[str]
    ) -> None:
        project = ChangeProject(tmp_path, change_format)
        before = project.snapshot()

        with pytest.raises(SESpecChangeFormatOff) as raised:
            project.creation().new(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert project.KEY in raised.value.message
        assert project.snapshot() == before

    def test_the_key_is_judged_before_the_ticket(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path, None)

        with pytest.raises(SESpecChangeFormatOff):
            project.creation().new("not a ticket")

    def test_on_delta_the_proposal_is_written_and_its_path_printed(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        living = project.snapshot()

        code = project.creation().new(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.proposal_path().is_file()
        assert f"{project.CHANGES}/{project.TICKET}.md" in project.output()
        assert str(project.root) not in project.output()
        after = project.snapshot()
        assert {name for name, data in after.items() if name not in living and data is not None} == {
            f"{project.CHANGES}/{project.TICKET}.md"
        }
        assert {name: after[name] for name in living} == living

    def test_the_new_proposal_is_open_and_holds_the_digest_of_every_living_page(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)

        project.creation().new(project.TICKET)

        text = project.proposal_path().read_text(encoding="utf-8")
        assert f"# Change proposal {project.TICKET}" in text
        assert f"- ticket: {project.TICKET}" in text
        assert "- state: open" in text
        assert "merged-at" not in text
        for heading in ("## Added", "## Modified", "## Removed", "## Base"):
            assert heading in text
        base = project.base()
        assert len(base) == 5
        for spec_id, digest in base.items():
            assert f"| {spec_id} | {digest} |" in text

    @pytest.mark.parametrize("ticket", ["", "T2", "T2.1", "t2.13", "2.13", "T2.13.1", "T2.13 ", "../T2.13"])
    def test_a_malformed_ticket_is_refused_with_nothing_written(self, tmp_path: Path, ticket: str) -> None:
        project = ChangeProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SESpecChangeTicketInvalid) as raised:
            project.creation().new(ticket)

        assert raised.value.EXIT_CODE == ExitCode.USAGE
        assert project.snapshot() == before

    def test_a_ticket_that_is_not_in_the_roadmap_is_refused_with_nothing_written(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        before = project.snapshot()

        with pytest.raises(SETicketUnknown):
            project.creation().new("T9.99")

        assert project.snapshot() == before

    def test_an_existing_proposal_is_refused_and_left_as_it_is(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_full_proposal()
        before = project.snapshot()

        with pytest.raises(SESpecChangeProposalExists) as raised:
            project.creation().new(project.TICKET)

        assert raised.value.EXIT_CODE == ExitCode.FAILURE
        assert project.snapshot() == before

    def test_an_archived_proposal_is_refused_with_nothing_written(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(
            modified={"BR-F4-01": project.modified_text()}, state="archived", merged_at="2026-12-11", archived=True
        )
        before = project.snapshot()

        with pytest.raises(SESpecChangeProposalExists):
            project.creation().new(project.TICKET)

        assert project.snapshot() == before

    def test_the_proposal_of_another_ticket_does_not_stop_a_new_one(self, tmp_path: Path) -> None:
        project = ChangeProject(tmp_path)
        project.write_proposal(modified={"BR-F4-01": project.modified_text()}, ticket=project.OTHER_TICKET)

        code = project.creation().new(project.TICKET)

        assert code == ExitCode.SUCCESS
        assert project.proposal_path().is_file()
        assert project.proposal_path(project.OTHER_TICKET).is_file()
