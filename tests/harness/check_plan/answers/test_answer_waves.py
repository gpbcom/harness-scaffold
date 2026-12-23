from __future__ import annotations

import copy
from pathlib import Path
from typing import Dict, List

import pytest

from bootstrap_harness.plans.answers.answer_waves import AnswerWaves
from bootstrap_harness.plans.models.exceptions import SEPlanError
from bootstrap_harness.plans.rendering.plan_reader import PlanReader

ROOT = Path(__file__).resolve().parents[4]
LEAD = "\n\nInterface (the tests and the code meet on it): "


def task(id: str, depends_on: List[str] = (), files: List[str] = (), **extra: str) -> Dict:
    return {"id": id, "title": id, "depends_on": list(depends_on), "files": list(files), "brief": "do it", **extra}


def waves(graph: List[Dict]) -> List[tuple]:
    return [(t["id"], t["wave"]) for t in graph]


class TestAnswerWaves:
    def test_tasks_without_a_dependency_are_in_wave_one(self) -> None:
        graph = AnswerWaves().graph([task("A"), task("B")])
        assert waves(graph) == [("A", 1), ("B", 1)]

    def test_a_task_is_one_wave_after_its_latest_dependency(self) -> None:
        tasks = [task("A"), task("B", ["A"]), task("C", ["B"]), task("D", ["A"]), task("E", ["C", "D"])]
        graph = AnswerWaves().graph(tasks)
        assert waves(graph) == [("A", 1), ("B", 2), ("D", 2), ("C", 3), ("E", 4)]

    def test_unknown_and_self_dependencies_are_dropped(self) -> None:
        graph = AnswerWaves().graph([task("A"), task("B", ["A", "Z", "B"])])
        assert graph[1]["depends_on"] == ["A"]
        assert waves(graph) == [("A", 1), ("B", 2)]

    def test_two_tasks_of_one_wave_sharing_a_file_are_split(self) -> None:
        tasks = [task("A", [], ["f"]), task("B", [], ["f"]), task("C", ["B"], ["g"]), task("D", [], ["h"])]
        graph = AnswerWaves().graph(tasks)
        assert waves(graph) == [("A", 1), ("D", 1), ("B", 2), ("C", 3)]

    def test_three_tasks_sharing_a_file_each_get_their_own_wave(self) -> None:
        graph = AnswerWaves().graph([task("A", [], ["f"]), task("B", [], ["f"]), task("C", [], ["f"])])
        assert waves(graph) == [("A", 1), ("B", 2), ("C", 3)]

    def test_a_cycle_raises_naming_a_task_of_it(self) -> None:
        with pytest.raises(SEPlanError, match=r"Dependency cycle through (A|B)\."):
            AnswerWaves().graph([task("A", ["B"]), task("B", ["A"])])

    def test_an_interface_missing_from_the_brief_is_appended(self) -> None:
        graph = AnswerWaves().graph([task("A", interface="  class X  ")])
        assert graph[0]["brief"] == "do it" + LEAD + "class X"
        assert graph[0]["interface"] == "class X"

    def test_an_interface_already_in_the_brief_is_not_appended_twice(self) -> None:
        graph = AnswerWaves().graph([{**task("A", interface="class X"), "brief": "uses class X here"}])
        assert graph[0]["brief"] == "uses class X here"

    @pytest.mark.parametrize("extra", [{}, {"interface": ""}, {"interface": "   "}, {"interface": None}])
    def test_a_missing_or_empty_interface_becomes_an_empty_string(self, extra: Dict) -> None:
        graph = AnswerWaves().graph([{**task("A"), **extra}])
        assert graph[0]["interface"] == ""
        assert graph[0]["brief"] == "do it"

    def test_the_output_is_sorted_by_wave_then_id(self) -> None:
        graph = AnswerWaves().graph([task("b"), task("a", ["b"]), task("c")])
        assert waves(graph) == [("b", 1), ("c", 1), ("a", 2)]

    def test_task_ids_past_k99_sort_after_k99_by_their_number(self) -> None:
        graph = AnswerWaves().graph([task("K100"), task("K11"), task("K99"), task("K02"), task("K101", ["K100"])])
        assert waves(graph) == [("K02", 1), ("K11", 1), ("K99", 1), ("K100", 1), ("K101", 2)]

    def test_a_shared_file_moves_k100_and_not_k99(self) -> None:
        graph = AnswerWaves().graph([task("K100", [], ["f"]), task("K99", [], ["f"])])
        assert waves(graph) == [("K99", 1), ("K100", 2)]

    def test_each_task_keeps_its_keys_in_order_with_wave_last(self) -> None:
        graph = AnswerWaves().graph([task("A", interface="x")])
        assert list(graph[0]) == [
            "id",
            "title",
            "depends_on",
            "files",
            "brief",
            "interface",
            "wave",
        ]

    def test_the_input_is_not_mutated(self) -> None:
        tasks = [task("A", [], ["f"]), task("B", ["A", "Z"], ["f"], interface="x")]
        before = copy.deepcopy(tasks)
        AnswerWaves().graph(tasks)
        assert tasks == before

    @pytest.mark.parametrize(
        ("graph", "expected"),
        [
            ([], (0, 0)),
            ([{"wave": 1}], (1, 1)),
            ([{"wave": 1}, {"wave": 2}, {"wave": 2}, {"wave": 3}], (3, 2)),
        ],
    )
    def test_widths_are_the_number_of_waves_and_the_widest_wave(self, graph: List[Dict], expected: tuple) -> None:
        assert AnswerWaves().widths(graph) == expected

    @pytest.mark.parametrize("ticket", ["T2.12", "T2.13"])
    def test_a_committed_plan_gives_the_same_graph_back(self, ticket: str) -> None:
        text = (ROOT / "docs" / "tickets" / ticket / "PLAN.md").read_text(encoding="utf-8")
        committed = PlanReader().read_graph(text)[1]
        tasks = [{key: value for key, value in t.items() if key != "wave"} for t in committed]
        graph = AnswerWaves().graph(tasks)
        assert graph == committed
        assert [list(t) for t in graph] == [list(t) for t in committed]
