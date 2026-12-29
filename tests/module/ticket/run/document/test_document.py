from __future__ import annotations

from typing import List

import pytest

from hscaffold.module.ticket.run.document.document import TicketDocumentGuard
from hscaffold.module.ticket.run.exception import SETicketRunDocumentClaimed
from tests.module.ticket.run.helpers import TICKET, a_task

NAMES = ["EXPLAIN.md", "IMPLEMENTATION.md", "PLAN.md", "PROGRESS.md", "REVIEW.md", "TICKET.md"]
ALL = [f"docs/tickets/{TICKET}/{name}" for name in NAMES]
PLAN = f"docs/tickets/{TICKET}/PLAN.md"
REVIEW = f"docs/tickets/{TICKET}/REVIEW.md"


class TestTicketDocumentGuard:
    def test_the_documents_are_the_six_of_the_folder_of_the_ticket(self) -> None:
        assert TicketDocumentGuard(TICKET).documents() == ALL

    @pytest.mark.parametrize("folder", ["work/T1.01", "work/T1.01/"], ids=["plain", "trailing-slash"])
    def test_a_given_folder_replaces_the_default_one(self, folder: str) -> None:
        guard = TicketDocumentGuard(TICKET, folder)
        assert guard.folder == "work/T1.01"
        assert guard.documents() == [f"work/T1.01/{name}" for name in NAMES]

    @pytest.mark.parametrize(
        ("path", "claimed"),
        [
            (PLAN, [PLAN]),
            (f"./{PLAN}", [PLAN]),
            (f"docs/tickets/{TICKET}/", ALL),
            (f"docs/tickets/{TICKET}", ALL),
            ("docs/tickets", ALL),
            ("docs", ALL),
        ],
        ids=["the-document", "a-leading-dot", "the-folder", "the-folder-bare", "the-tickets-folder", "docs"],
    )
    def test_a_path_that_gives_a_document_claims_it(self, path: str, claimed: List[str]) -> None:
        assert TicketDocumentGuard(TICKET).claimed(a_task("K01"), [path]) == claimed

    def test_the_claimed_documents_come_once_each_in_the_order_of_the_documents(self) -> None:
        guard = TicketDocumentGuard(TICKET)
        assert guard.claimed(a_task("K01"), [REVIEW, PLAN, REVIEW]) == [PLAN, REVIEW]
        assert guard.claimed(a_task("K01"), ["docs", PLAN]) == ALL

    def test_a_document_the_task_lists_exactly_is_not_claimed(self) -> None:
        task = a_task("K01", files=[PLAN])
        guard = TicketDocumentGuard(TICKET)
        assert guard.claimed(task, task.files) == []
        assert guard.claimed(task, [f"docs/tickets/{TICKET}"]) == [path for path in ALL if path != PLAN]

    @pytest.mark.parametrize(
        "path",
        [
            f"docs/tickets/{TICKET}/tests-evidences/x.md",
            "docs/technical/",
            "docs/tickets/T1.02/",
            "docs/tickets/T1.02/PLAN.md",
            "src/app.py",
        ],
        ids=["an-evidence", "other-docs", "another-ticket-folder", "another-ticket-plan", "a-source-file"],
    )
    def test_a_path_that_gives_no_document_claims_nothing(self, path: str) -> None:
        assert TicketDocumentGuard(TICKET).claimed(a_task("K01"), [path]) == []

    def test_a_check_of_paths_that_claim_nothing_passes(self) -> None:
        TicketDocumentGuard(TICKET).check(a_task("K01"), ["src/app.py"])

    def test_a_check_of_a_claimed_document_names_the_task_and_the_document(self) -> None:
        with pytest.raises(SETicketRunDocumentClaimed) as error:
            TicketDocumentGuard(TICKET).check(a_task("K07"), ["src/app.py", REVIEW])
        assert "K07" in error.value.cause
        assert REVIEW in error.value.cause
