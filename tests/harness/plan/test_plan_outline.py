from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
import pytest

# First-party imports
from bootstrap_harness.models.json_types import JsonTypes
from bootstrap_harness.plans.commands.plan_command import PlanCommand

TICKET = "T9.99"
OUTLINE_KEYS = {"id", "title", "agent", "depends_on", "files", "wave"}
OUTLINE_BUDGET_BYTES = 4_000
TASK_COUNT = 30
BIG_TASK_COUNT = 44
BIG_FILE_COUNT = 300
RUNNER_LIMIT_CHARS = 30_000
FOLDERS = (
    "frontend/devops/src/views/work/requests",
    "backend/devops/src/erp_devops/service/work/requests",
    "backend/devops/tests/service/work/requests/request_service",
)
INTERFACE = "class Thing: def run(self) -> None. " * 100


def a_task(number: int) -> JsonTypes.Object:
    return {
        "id": f"K{number:02d}",
        "title": f"Task {number}",
        "agent": "implementer",
        "depends_on": [],
        "files": [f"src/thing_{number}.py"],
        "brief": f"Build it. Interface: {INTERFACE}",
        "done_when": "The tests pass. " * 20,
        "interface": INTERFACE,
        "wave": 1,
    }


def a_big_plan() -> List[JsonTypes.Object]:
    tasks = [a_task(n) for n in range(1, BIG_TASK_COUNT + 1)]
    for index in range(BIG_FILE_COUNT):
        extension = "vue" if index % 3 == 0 else "py"
        path = f"{FOLDERS[index % len(FOLDERS)]}/a_long_descriptive_file_name_{index:03d}.{extension}"
        files = tasks[index % BIG_TASK_COUNT]["files"]
        assert isinstance(files, list)
        files.append(path)
    return tasks


def flat(files: Dict[str, List[str]]) -> List[str]:
    return [folder + name for folder, names in files.items() for name in names]


def write_plan(root: Path, tasks: List[JsonTypes.Object]) -> None:
    folder = root / "docs" / "tickets" / TICKET
    folder.mkdir(parents=True)
    (folder / "PLAN.md").write_text(f"# Plan\n\n## Task graph\n\n```json\n{json.dumps(tasks)}\n```\n", encoding="utf-8")


def outline_of(root: Path, tasks: List[JsonTypes.Object], capsys: pytest.CaptureFixture[str]) -> str:
    write_plan(root, tasks)
    assert PlanCommand(root=root).main(["outline", "--ticket", TICKET]) == 0
    return capsys.readouterr().out


class TestPlanOutline:
    def test_the_outline_leaves_out_a_long_interface(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        printed = outline_of(tmp_path, [a_task(1)], capsys)
        assert INTERFACE not in printed
        assert "interface" not in json.loads(printed)[0]

    def test_the_outline_holds_only_the_keys_the_gate_reads(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        outline = json.loads(outline_of(tmp_path, [a_task(1)], capsys))
        assert set(outline[0]) <= OUTLINE_KEYS

    def test_the_outline_of_a_big_plan_stays_small_enough_to_relay(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        printed = outline_of(tmp_path, [a_task(n) for n in range(1, TASK_COUNT + 1)], capsys)
        assert len(printed.encode("utf-8")) < OUTLINE_BUDGET_BYTES

    def test_the_outline_of_a_plan_of_44_tasks_and_300_paths_fits_the_runner_limit(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        printed = outline_of(tmp_path, a_big_plan(), capsys)
        assert len(printed) < RUNNER_LIMIT_CHARS

    def test_the_grouped_files_expand_back_to_the_files_of_the_plan_in_order(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        plan = a_big_plan()
        outline = json.loads(outline_of(tmp_path, plan, capsys))
        for expanded, task in zip(outline, plan, strict=True):
            files = flat(expanded["files"])
            assert sorted(files) == sorted(task["files"])
            for folder in FOLDERS:
                assert [f for f in files if f.startswith(folder + "/")] == [
                    f for f in task["files"] if f.startswith(folder + "/")
                ]

    def test_a_file_at_the_root_is_grouped_under_an_empty_folder(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        task = {**a_task(1), "files": ["pyproject.toml", "src/a.py", "src/b.py"]}
        outline = json.loads(outline_of(tmp_path, [task], capsys))
        assert outline[0]["files"] == {"": ["pyproject.toml"], "src/": ["a.py", "b.py"]}

    def test_every_task_prints_its_keys_in_one_order_wave_before_its_files(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        shuffled = dict(reversed(list(a_task(2).items())))
        unlisted = {**a_task(3), "note": "kept"}
        outline = json.loads(outline_of(tmp_path, [a_task(1), shuffled, unlisted], capsys))
        order = ["id", "title", "agent", "wave", "depends_on", "files"]
        assert [list(entry) for entry in outline] == [order, order, [*order, "note"]]

    def test_the_outline_is_printed_compact(self, tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
        printed = outline_of(tmp_path, [a_task(1)], capsys)
        assert ", " not in printed
        assert '": ' not in printed

    def test_the_task_command_still_prints_the_brief_with_its_interface(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        write_plan(tmp_path, [a_task(1)])
        assert PlanCommand(root=tmp_path).main(["task", "--ticket", TICKET, "--id", "K01"]) == 0
        assert INTERFACE in capsys.readouterr().out
