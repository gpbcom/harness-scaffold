from __future__ import annotations

from pathlib import Path

import pytest

from hscaffold.module.ticket.assignee.exception import SETicketAssigneePageMissing
from hscaffold.module.ticket.assignee.page.page import TicketAssigneePage

TITLE = "# T5.23: A ticket with an é\n"
STATUS = "**Status:** Planned\n"
BODY = "## Roadmap\n\n- One line.\n"
PAGE = f"{TITLE}\n{STATUS}\n{BODY}"
ASSIGNED_PAGE = f"{TITLE}\n{STATUS}\n**Assignee:** @alice\n\n{BODY}"


class TestTicketAssigneePage:
    def test_a_folder_without_a_page_has_no_assignee(self, tmp_path: Path) -> None:
        assert TicketAssigneePage(tmp_path).read() is None

    def test_a_page_without_an_assignee_line_has_no_assignee(self, tmp_path: Path) -> None:
        (tmp_path / "TICKET.md").write_text(PAGE, encoding="utf-8")

        assert TicketAssigneePage(tmp_path).read() is None

    def test_the_assignee_is_read_without_its_at_sign(self, tmp_path: Path) -> None:
        (tmp_path / "TICKET.md").write_text(ASSIGNED_PAGE, encoding="utf-8")

        assert TicketAssigneePage(tmp_path).read() == "alice"

    @pytest.mark.parametrize("login", ["alice", "@alice"])
    def test_the_assignee_is_written_after_the_status_line(self, tmp_path: Path, login: str) -> None:
        (tmp_path / "TICKET.md").write_text(PAGE, encoding="utf-8")
        page = TicketAssigneePage(tmp_path)

        changed = page.write(login)

        assert changed is True
        assert (tmp_path / "TICKET.md").read_bytes() == ASSIGNED_PAGE.encode("utf-8")
        assert page.read() == "alice"

    def test_the_assignee_of_a_page_without_a_status_line_is_written_after_the_title(self, tmp_path: Path) -> None:
        (tmp_path / "TICKET.md").write_text(f"{TITLE}\n{BODY}", encoding="utf-8")

        changed = TicketAssigneePage(tmp_path).write("alice")

        assert changed is True
        expected = f"{TITLE}\n**Assignee:** @alice\n\n{BODY}"
        assert (tmp_path / "TICKET.md").read_bytes() == expected.encode("utf-8")

    def test_another_login_replaces_the_assignee_line(self, tmp_path: Path) -> None:
        (tmp_path / "TICKET.md").write_text(ASSIGNED_PAGE, encoding="utf-8")
        page = TicketAssigneePage(tmp_path)

        changed = page.write("bob")

        assert changed is True
        expected = ASSIGNED_PAGE.replace("@alice", "@bob")
        assert (tmp_path / "TICKET.md").read_bytes() == expected.encode("utf-8")
        assert page.read() == "bob"

    @pytest.mark.parametrize("login", ["alice", "@alice"])
    def test_writing_the_same_login_again_changes_nothing(self, tmp_path: Path, login: str) -> None:
        (tmp_path / "TICKET.md").write_text(PAGE, encoding="utf-8")
        page = TicketAssigneePage(tmp_path)
        page.write("alice")
        written = (tmp_path / "TICKET.md").read_bytes()

        changed = page.write(login)

        assert changed is False
        assert (tmp_path / "TICKET.md").read_bytes() == written

    def test_a_written_page_has_lf_line_ends_only(self, tmp_path: Path) -> None:
        (tmp_path / "TICKET.md").write_bytes(PAGE.replace("\n", "\r\n").encode("utf-8"))

        TicketAssigneePage(tmp_path).write("alice")

        assert (tmp_path / "TICKET.md").read_bytes() == ASSIGNED_PAGE.encode("utf-8")

    def test_writing_to_a_folder_without_a_page_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(SETicketAssigneePageMissing):
            TicketAssigneePage(tmp_path).write("alice")

        assert not (tmp_path / "TICKET.md").exists()
