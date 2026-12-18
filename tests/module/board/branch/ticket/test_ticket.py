from __future__ import annotations

# Standard library imports
from typing import List, Optional

# Third-party imports
import pytest

# First-party imports
from hscaffold.module.board.branch.ticket.ticket import BranchTicket


class TestTicket:
    @pytest.mark.parametrize(
        ("name", "expected"),
        [
            ("feature/T6.05", "T6.05"),
            ("feature/T6.05-verdicts", "T6.05"),
            ("team/T6.05/qa", "T6.05"),
            ("feature/T6.051", None),
            ("feature/xT6.05", None),
            ("feature/billing", None),
        ],
    )
    def test_the_ticket_of_a_branch_name(self, name: str, expected: Optional[str]) -> None:
        assert BranchTicket().of_branch(name) == expected

    @pytest.mark.parametrize(
        ("subject", "expected"),
        [
            ("T6.05: Title", "T6.05"),
            ("T6.05 Title", "T6.05"),
            ('Revert "T6.05: Title"', None),
            ("Title of T6.05", None),
        ],
    )
    def test_the_ticket_of_a_subject(self, subject: str, expected: Optional[str]) -> None:
        assert BranchTicket().of_subject(subject) == expected

    def test_done_lists_the_ids_the_subjects_start_with(self) -> None:
        subjects: List[str] = ["T6.05: Title", "T1.01 Other", "No ticket here", 'Revert "T2.02: x"']
        assert BranchTicket().done(subjects) == {"T6.05", "T1.01"}
