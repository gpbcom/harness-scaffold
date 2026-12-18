from __future__ import annotations

# Standard library imports
import random
import time
from itertools import combinations
from typing import Dict, List, Set

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.tickets.group.start_choice import StartChoice


def tickets_of(count: int) -> List[str]:
    return [f"T9.{index:02d}" for index in range(count)]


def random_conflicts(tickets: List[str], density: float, seed: int) -> Dict[str, Set[str]]:
    draw = random.Random(seed)
    conflicts: Dict[str, Set[str]] = {}
    for one, other in combinations(tickets, 2):
        if draw.random() < density:
            conflicts.setdefault(one, set()).add(other)
    return conflicts


def brute_force(tickets: List[str], conflicts: Dict[str, Set[str]]) -> List[str]:
    """Every subset, largest first, each size in lexicographic order of the tickets' positions."""
    clash = {(a, b) for a, others in conflicts.items() for b in others} | {
        (b, a) for a, others in conflicts.items() for b in others
    }
    for size in range(len(tickets), 0, -1):
        for subset in combinations(tickets, size):
            if not any(pair in clash for pair in combinations(subset, 2)):
                return list(subset)
    return []


class TestStartChoice:
    def test_one_ticket_that_conflicts_with_three_others_is_left_out(self) -> None:
        conflicts = {"T3.09": {"T3.13", "T3.32", "T5.22"}}
        chosen = StartChoice().largest(["T3.09", "T3.13", "T3.32", "T5.22"], conflicts)
        assert chosen == ["T3.13", "T3.32", "T5.22"]

    def test_of_sets_of_one_size_the_earliest_in_roadmap_order_wins(self) -> None:
        conflicts = {"A": {"B"}, "B": {"C"}, "C": {"D"}}
        assert StartChoice().largest(["A", "B", "C", "D"], conflicts) == ["A", "C"]
        assert StartChoice().largest(["D", "C", "B", "A"], conflicts) == ["D", "B"]

    def test_a_conflict_named_on_one_side_holds_both_ways(self) -> None:
        assert StartChoice().largest(["A", "B"], {"B": {"A"}}) == ["A"]

    def test_no_candidate_gives_no_ticket(self) -> None:
        assert StartChoice().largest([], {}) == []

    @pytest.mark.parametrize("density", [0.1, 0.3, 0.5, 0.8])
    @pytest.mark.parametrize("seed", range(5))
    def test_the_choice_is_the_largest_set_and_the_earliest_of_its_size(self, density: float, seed: int) -> None:
        tickets = tickets_of(12)
        conflicts = random_conflicts(tickets, density, seed)
        assert StartChoice().largest(tickets, conflicts) == brute_force(tickets, conflicts)

    @pytest.mark.parametrize("density", [0.0, 0.1, 0.2, 0.3, 0.5, 0.8, 1.0])
    def test_thirty_tickets_are_chosen_well_under_a_second(self, density: float) -> None:
        tickets = tickets_of(30)
        conflicts = random_conflicts(tickets, density, 7)
        started = time.perf_counter()
        chosen = StartChoice().largest(tickets, conflicts)
        assert time.perf_counter() - started < 0.5
        assert not any(other in conflicts.get(one, set()) for one, other in combinations(chosen, 2))
