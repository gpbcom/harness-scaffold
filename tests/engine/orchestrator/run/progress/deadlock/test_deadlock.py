from __future__ import annotations

# Standard library imports
from itertools import permutations
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from hscaffold.engine.orchestrator.run.progress.deadlock.deadlock import DeadlockFinder
from hscaffold.model.engine.orchestrator.run.progress.partner.partner import TaskPartners


class TestDeadlockFinder:
    def test_two_tasks_that_block_each_other_are_each_others_partners(self) -> None:
        found = DeadlockFinder().partners({"K09": ["K10"], "K10": ["K09"]})
        assert found == [
            TaskPartners(task_id="K09", partners=["K10"]),
            TaskPartners(task_id="K10", partners=["K09"]),
        ]

    def test_a_cycle_of_three_gives_each_task_the_other_two_sorted(self) -> None:
        found = DeadlockFinder().partners({"K03": ["K01"], "K01": ["K02"], "K02": ["K03"]})
        assert found == [
            TaskPartners(task_id="K01", partners=["K02", "K03"]),
            TaskPartners(task_id="K02", partners=["K01", "K03"]),
            TaskPartners(task_id="K03", partners=["K01", "K02"]),
        ]

    def test_a_task_that_waits_on_a_cycle_without_being_on_it_has_no_partner(self) -> None:
        found = DeadlockFinder().partners({"K01": ["K02"], "K02": ["K01"], "K03": ["K01"]})
        assert found == [
            TaskPartners(task_id="K01", partners=["K02"]),
            TaskPartners(task_id="K02", partners=["K01"]),
        ]

    def test_a_blocker_named_twice_is_one_partner(self) -> None:
        found = DeadlockFinder().partners({"K01": ["K02", "K02"], "K02": ["K01", "K01"]})
        assert found == [
            TaskPartners(task_id="K01", partners=["K02"]),
            TaskPartners(task_id="K02", partners=["K01"]),
        ]

    def test_a_task_that_also_blocks_itself_is_not_its_own_partner(self) -> None:
        found = DeadlockFinder().partners({"K01": ["K01", "K02"], "K02": ["K01"]})
        assert found == [
            TaskPartners(task_id="K01", partners=["K02"]),
            TaskPartners(task_id="K02", partners=["K01"]),
        ]

    @pytest.mark.parametrize(
        "blocked_by",
        [
            {},
            {"K01": []},
            {"K01": ["K02"], "K02": ["K03"], "K03": []},
            {"K01": ["K01"]},
            {"K01": ["K99"]},
            {"K01": ["K02"], "K02": ["K99"]},
        ],
        ids=["no task", "no blocker", "chain", "itself", "unknown task", "chain to an unknown task"],
    )
    def test_tasks_on_no_cycle_have_no_partner(self, blocked_by: Dict[str, List[str]]) -> None:
        assert DeadlockFinder().partners(blocked_by) == []

    def test_the_result_is_the_same_whatever_the_order_of_the_input(self) -> None:
        entries = [("K01", ["K02", "K04"]), ("K02", ["K03"]), ("K03", ["K01"]), ("K04", [])]
        expected = [
            TaskPartners(task_id="K01", partners=["K02", "K03"]),
            TaskPartners(task_id="K02", partners=["K01", "K03"]),
            TaskPartners(task_id="K03", partners=["K01", "K02"]),
        ]
        for order in permutations(entries):
            for step in (1, -1):
                blocked_by = {task: blockers[::step] for task, blockers in order}
                assert DeadlockFinder().partners(blocked_by) == expected
