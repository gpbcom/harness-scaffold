from __future__ import annotations

# Standard library imports
import json
from itertools import pairwise
from pathlib import Path
from typing import List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.commands.plan_command import PlanCommand

TICKET = "T9.99"
TASK_COUNT = 117
BOUND_CHARS_MAX = 8_000
HUGE_FILE_COUNT = 800
FOLDERS = (
    "src/hscaffold/extension/adapter/ai/open/session/stream",
    "tests/extension/adapter/ai/open/session/stream/reader",
    "docs/specs/03-technical/t07-artifacts/screens",
)


def a_task(number: int, file_count: int = 1, title: str = "") -> JsonTypes.Object:
    files: List[JsonTypes.Value] = [f"{FOLDERS[n % len(FOLDERS)]}/thing_{number}_{n}.py" for n in range(file_count)]
    return {
        "id": f"K{number:03d}",
        "title": title or f"Task {number}",
        "agent": "implementer",
        "depends_on": [f"K{number - 1:03d}"] if number > 1 else [],
        "files": files,
        "brief": "Build it.",
        "done_when": "The tests pass.",
        "interface": "",
        "wave": 1 + number // 20,
    }


def uneven_tasks() -> List[JsonTypes.Object]:
    """Return T7.05's shape: 117 tasks of one to some thirty files, whose sizes differ tenfold."""
    return [
        a_task(n, 1 + (n * 7) % 31, "Write " + "the part of the screen " * (n % 5)) for n in range(1, TASK_COUNT + 1)
    ]


def write_plan(root: Path, tasks: List[JsonTypes.Object]) -> None:
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True)
    (folder / "PLAN.md").write_text(f"# Plan\n\n## Task graph\n\n```json\n{json.dumps(tasks)}\n```\n", encoding="utf-8")


def printed(root: Path, capsys: pytest.CaptureFixture[str], *arguments: str) -> str:
    assert PlanCommand(root=root).main(["outline", "--ticket", TICKET, *arguments]) == 0
    return capsys.readouterr().out.strip()


class TestPlanOutlineParts:
    """TKT-7: ``plan.py outline`` is read in parts cut by size, never by task count, so no runner sums one up.

    T7.05's 117 tasks, cut into three parts by count, gave parts of 22.5 KB, 25.9 KB and 29.0 KB: the haiku runners of
    parts 2 and 3 summed them up in place of copying them, and the run stopped on "The plan outline or the integrated
    tasks could not be read".
    """

    def test_the_bound_is_well_under_the_smallest_part_a_runner_summed_up(self) -> None:
        assert 0 < PlanCommand.PART_SIZE_CHARS_MAX <= BOUND_CHARS_MAX

    def test_parts_prints_only_the_number_of_parts(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        write_plan(tmp_path, uneven_tasks())
        whole = printed(tmp_path, capsys)
        count = printed(tmp_path, capsys, "--parts")
        assert count.isdigit()
        assert int(count) > len(whole) // PlanCommand.PART_SIZE_CHARS_MAX

    def test_each_part_of_an_uneven_plan_stays_under_the_bound_and_they_join_into_the_whole(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, uneven_tasks())
        whole = json.loads(printed(tmp_path, capsys))
        count = int(printed(tmp_path, capsys, "--parts"))
        joined: List[JsonTypes.Value] = []
        for index in range(1, count + 1):
            part = printed(tmp_path, capsys, "--part", f"{index}/{count}")
            assert len(part) <= PlanCommand.PART_SIZE_CHARS_MAX, (index, len(part))
            assert json.loads(part), index
            joined.extend(json.loads(part))
        assert joined == whole

    def test_a_part_is_as_full_as_the_bound_allows(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        write_plan(tmp_path, uneven_tasks())
        count = int(printed(tmp_path, capsys, "--parts"))
        parts = [json.loads(printed(tmp_path, capsys, "--part", f"{n}/{count}")) for n in range(1, count + 1)]
        for part, following in pairwise(parts):
            grown = json.dumps([*part, following[0]], ensure_ascii=False, separators=(",", ":"))
            assert len(grown) > PlanCommand.PART_SIZE_CHARS_MAX

    def test_a_task_larger_than_the_bound_is_alone_in_its_part(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(1), a_task(2, HUGE_FILE_COUNT), a_task(3)])
        assert printed(tmp_path, capsys, "--parts") == "3"
        ids = [[task["id"] for task in json.loads(printed(tmp_path, capsys, "--part", f"{n}/3"))] for n in (1, 2, 3)]
        assert ids == [["K001"], ["K002"], ["K003"]]

    def test_a_small_plan_is_one_part(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        write_plan(tmp_path, [a_task(n) for n in range(1, 6)])
        assert printed(tmp_path, capsys, "--parts") == "1"
        assert json.loads(printed(tmp_path, capsys, "--part", "1/1")) == json.loads(printed(tmp_path, capsys))

    def test_a_part_beyond_the_count_is_empty(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        write_plan(tmp_path, [a_task(1)])
        assert [task["id"] for task in json.loads(printed(tmp_path, capsys, "--part", "1/3"))] == ["K001"]
        assert json.loads(printed(tmp_path, capsys, "--part", "2/3")) == []
        assert json.loads(printed(tmp_path, capsys, "--part", "3/3")) == []

    def test_fewer_parts_than_the_outline_has_are_refused(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(1), a_task(2, HUGE_FILE_COUNT), a_task(3)])
        assert PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", "1/2"]) == 1
        assert "has 3 parts" in capsys.readouterr().out

    @pytest.mark.parametrize("part", ["0/3", "4/3", "1/0", "1", "a/b", "1/3/3"])
    def test_an_invalid_part_is_refused(self, tmp_path: Path, part: str) -> None:
        write_plan(tmp_path, [a_task(1)])
        with pytest.raises(SystemExit) as refused:
            PlanCommand(root=tmp_path).main(["outline", "--ticket", TICKET, "--part", part])
        assert refused.value.code == 2

    @pytest.mark.parametrize(
        "argv",
        [
            ["task", "--ticket", TICKET, "--id", "K001", "--part", "1/3"],
            ["task", "--ticket", TICKET, "--id", "K001", "--parts"],
            ["outline", "--ticket", TICKET, "--parts", "--part", "1/3"],
        ],
    )
    def test_a_part_or_the_count_is_refused_elsewhere(self, tmp_path: Path, argv: List[str]) -> None:
        write_plan(tmp_path, [a_task(1)])
        with pytest.raises(SystemExit) as refused:
            PlanCommand(root=tmp_path).main(argv)
        assert refused.value.code == 2
