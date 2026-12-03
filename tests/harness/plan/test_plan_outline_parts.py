from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.commands.plan_command import PlanCommand

TICKET = "T9.99"
TASK_COUNT = 83
PARTS = 3


def a_task(number: int) -> JsonTypes.Object:
    return {
        "id": f"K{number:02d}",
        "title": f"Task {number}",
        "agent": "implementer",
        "depends_on": [],
        "files": [f"src/thing_{number}.py"],
        "brief": "Build it.",
        "done_when": "The tests pass.",
        "interface": "",
        "wave": 1,
    }


def write_plan(root: Path, tasks: List[JsonTypes.Object]) -> None:
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True)
    (folder / "PLAN.md").write_text(f"# Plan\n\n## Task graph\n\n```json\n{json.dumps(tasks)}\n```\n", encoding="utf-8")


class TestPlanOutlineParts:
    """TKT-7: ``plan.py outline --part I/N`` prints the I-th of N slices, so that no runner relays the whole outline."""

    def test_the_parts_join_into_the_whole_outline_in_plan_order(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(n) for n in range(1, TASK_COUNT + 1)])
        assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET]) == 0
        whole = json.loads(capsys.readouterr().out)
        joined: List[JsonTypes.Value] = []
        for index in range(1, PARTS + 1):
            assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", f"{index}/{PARTS}"]) == 0
            joined.extend(json.loads(capsys.readouterr().out))
        assert joined == whole

    def test_each_part_is_about_a_third_of_the_outline(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(n) for n in range(1, TASK_COUNT + 1)])
        sizes = []
        for index in range(1, PARTS + 1):
            assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", f"{index}/{PARTS}"]) == 0
            sizes.append(len(json.loads(capsys.readouterr().out)))
        assert sizes == [27, 28, 28]

    def test_a_part_of_a_plan_smaller_than_the_parts_may_be_empty(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(1)])
        assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", "1/3"]) == 0
        assert json.loads(capsys.readouterr().out) == []
        assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", "3/3"]) == 0
        assert [task["id"] for task in json.loads(capsys.readouterr().out)] == ["K01"]

    @pytest.mark.parametrize("part", ["0/3", "4/3", "1/0", "1", "a/b", "1/3/3"])
    def test_an_invalid_part_is_refused(self, tmp_path: Path, part: str) -> None:
        write_plan(tmp_path, [a_task(1)])
        with pytest.raises(SystemExit) as refused:
            PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", part])
        assert refused.value.code == 2

    def test_a_part_is_refused_for_another_command(self, tmp_path: Path) -> None:
        write_plan(tmp_path, [a_task(1)])
        with pytest.raises(SystemExit) as refused:
            PlanCommand(root=tmp_path).main(["task", "--ticket", TICKET, "--id", "K01", "--part", "1/3"])
        assert refused.value.code == 2
