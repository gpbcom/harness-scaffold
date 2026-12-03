from __future__ import annotations

# Standard library imports
from typing import List, Optional, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.reports.phases.phase_numbers import PhaseNumbers


class TestPhaseNumbers:
    @pytest.mark.parametrize(("ticket", "expected"), [("T0.10", 0), ("T10.03", 10), ("E0.1", None), ("T1.1", None)])
    def test_a_ticket_is_in_the_phase_of_its_first_number(self, ticket: str, expected: Optional[int]) -> None:
        assert PhaseNumbers().phase_of(ticket) == expected

    def test_the_tickets_of_a_phase_are_in_id_order(self) -> None:
        found = PhaseNumbers().phases_of(["T1.10", "T0.02", "T1.02", "T0.01"])
        assert found == {0: ["T0.01", "T0.02"], 1: ["T1.02", "T1.10"]}

    @pytest.mark.parametrize(
        ("done", "expected"),
        [({"T0.01", "T0.02"}, [0]), ({"T0.01"}, []), ({"T0.01", "T0.02", "T1.01"}, [0, 1]), (set(), [])],
    )
    def test_a_phase_is_done_when_all_its_tickets_are(self, done: Set[str], expected: List[int]) -> None:
        assert PhaseNumbers().done_phases(["T0.01", "T0.02", "T1.01"], done) == expected
