from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import pytest

from hscaffold.model.module.ticket.row.row import RoadmapTicketRow
from hscaffold.module.ticket.group.choice.choice import TicketStartChoice
from tests.module.ticket.start.rule.rule.helpers import a_row

FIRST = "T1.01"
SECOND = "T1.02"
THIRD = "T1.03"
FOURTH = "T1.04"
FIFTH = "T1.05"
UNKNOWN = "T9.99"


class TestTicketStartChoice:
    @pytest.mark.parametrize(
        ("tickets", "conflicts", "expected"),
        [
            pytest.param(
                [FIRST, SECOND, THIRD],
                [(FIRST, SECOND), (FIRST, THIRD)],
                [SECOND, THIRD],
                id="the-largest-set-beats-the-first-ticket",
            ),
            pytest.param(
                [FIRST, SECOND, THIRD, FOURTH, FIFTH],
                [(SECOND, FOURTH)],
                [FIRST, SECOND, THIRD, FIFTH],
                id="five-tickets-two-conflicting-give-four",
            ),
            pytest.param(
                [FIRST, SECOND, THIRD],
                [(THIRD, FIRST), (THIRD, SECOND)],
                [FIRST, SECOND],
                id="a-conflict-named-on-one-side-holds-both-ways",
            ),
            pytest.param(
                [FIRST, SECOND],
                [(FIRST, UNKNOWN), (UNKNOWN, SECOND), (FOURTH, FIFTH)],
                [FIRST, SECOND],
                id="unknown-ids-in-conflicts-are-ignored",
            ),
            pytest.param(
                [FIRST, SECOND, THIRD, FOURTH],
                [(FIRST, SECOND), (SECOND, THIRD), (THIRD, FOURTH), (FOURTH, FIRST)],
                [FIRST, THIRD],
                id="the-earliest-of-equal-sets-wins",
            ),
            pytest.param(
                [SECOND, FIRST],
                [(FIRST, SECOND)],
                [SECOND],
                id="the-earliest-is-the-first-given-not-the-lowest-id",
            ),
            pytest.param(
                [THIRD, FIRST, SECOND],
                [(FIRST, THIRD)],
                [THIRD, SECOND],
                id="the-set-keeps-the-given-order",
            ),
            pytest.param([], [(FIRST, SECOND)], [], id="no-ticket"),
        ],
    )
    def test_the_largest_set_of_tickets_that_can_run_together_is_chosen(
        self, tickets: List[str], conflicts: List[Tuple[str, str]], expected: List[str]
    ) -> None:
        assert TicketStartChoice().largest(tickets, conflicts) == expected

    @pytest.mark.parametrize(
        ("cap", "expected"),
        [
            pytest.param(None, [SECOND, THIRD, FOURTH], id="no-cap"),
            pytest.param(5, [SECOND, THIRD, FOURTH], id="a-cap-above-the-set"),
            pytest.param(2, [SECOND, THIRD], id="the-first-two"),
            pytest.param(1, [SECOND], id="the-cap-applies-after-the-choice"),
            pytest.param(0, [], id="none"),
            pytest.param(-1, [], id="below-none"),
        ],
    )
    def test_the_cap_keeps_the_first_tickets_of_the_largest_set(self, cap: Optional[int], expected: List[str]) -> None:
        conflicts = [(FIRST, SECOND), (FIRST, THIRD), (FIRST, FOURTH)]

        assert TicketStartChoice().largest([FIRST, SECOND, THIRD, FOURTH], conflicts, cap=cap) == expected

    @pytest.mark.parametrize(
        "given",
        [
            [FIRST, SECOND, THIRD],
            [THIRD, SECOND, FIRST],
            [SECOND, THIRD, FIRST],
        ],
    )
    def test_a_chain_is_ordered_from_its_root_whatever_the_given_order(self, given: List[str]) -> None:
        rows = [a_row(FIRST), a_row(SECOND, [FIRST]), a_row(THIRD, [SECOND])]

        assert TicketStartChoice().order(given, rows) == [FIRST, SECOND, THIRD]

    @pytest.mark.parametrize(
        ("rival_dependents", "given", "expected"),
        [
            pytest.param(2, ["T2.01", FIRST], [FIRST, "T2.01"], id="above-two"),
            pytest.param(3, ["T2.01", FIRST], ["T2.01", FIRST], id="ties-with-three"),
            pytest.param(3, [FIRST, "T2.01"], [FIRST, "T2.01"], id="ties-with-three-reversed"),
            pytest.param(4, [FIRST, "T2.01"], ["T2.01", FIRST], id="below-four"),
        ],
    )
    def test_a_diamond_counts_each_dependent_once(
        self, rival_dependents: int, given: List[str], expected: List[str]
    ) -> None:
        rows: List[RoadmapTicketRow] = [
            a_row(FIRST),
            a_row(SECOND, [FIRST]),
            a_row(THIRD, [FIRST]),
            a_row(FOURTH, [SECOND, THIRD]),
            a_row("T2.01"),
        ]
        rows += [a_row(f"T3.{number:02d}", ["T2.01"]) for number in range(1, rival_dependents + 1)]

        assert TicketStartChoice().order(given, rows) == expected

    def test_a_cycle_of_tickets_ends(self) -> None:
        rows = [a_row(FIRST, [SECOND]), a_row(SECOND, [FIRST]), a_row(THIRD, [SECOND])]

        assert TicketStartChoice().order([THIRD, SECOND, FIRST], rows) == [SECOND, FIRST, THIRD]

    @pytest.mark.parametrize(
        ("prerequisites", "given", "expected"),
        [
            pytest.param(
                {FIRST: [], SECOND: [], THIRD: []},
                [THIRD, FIRST, SECOND],
                [THIRD, FIRST, SECOND],
                id="ties-keep-the-given-order",
            ),
            pytest.param(
                {FIRST: [], SECOND: [], THIRD: [FIRST], FOURTH: [SECOND]},
                [SECOND, FIRST],
                [SECOND, FIRST],
                id="equal-work-keeps-the-given-order",
            ),
            pytest.param(
                {FIRST: [], SECOND: [FIRST]},
                [UNKNOWN, SECOND, FIRST],
                [FIRST, UNKNOWN, SECOND],
                id="an-id-with-no-row-counts-none",
            ),
            pytest.param({}, [SECOND, FIRST], [SECOND, FIRST], id="no-row"),
            pytest.param({FIRST: []}, [], [], id="no-ticket"),
        ],
    )
    def test_the_tickets_are_ordered_by_the_work_after_them(
        self, prerequisites: Dict[str, List[str]], given: List[str], expected: List[str]
    ) -> None:
        rows = [a_row(ticket, needed) for ticket, needed in prerequisites.items()]

        assert TicketStartChoice().order(given, rows) == expected

    def test_the_ticket_with_the_most_work_after_it_goes_first_into_the_set(self) -> None:
        rows = [a_row(FIRST), a_row(SECOND), a_row(THIRD, [SECOND])]
        choice = TicketStartChoice()

        ordered = choice.order([FIRST, SECOND], rows)

        assert choice.largest(ordered, [(FIRST, SECOND)]) == [SECOND]
