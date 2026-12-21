"""A task blocked by a file of a finished task of its own wave is retried once that owner is integrated (TKT-19, L-134).

In T6.06 (2026-12-21) K04's ``conftest.py`` imported ``SampleRelease`` from K02's ``sample_release.py``, as its brief
required. Both were test-writers of wave 1. K04 ran in a worktree without K02's file and was blocked by it; K02 was
done, but the wave retried K04 before integrating K02, so the retry's worktree still lacked the file, K04 was blocked
again, and the run stopped with "Wave 1: K04 not done after one retry". A worker's worktree starts from the ticket's
home, so the owner is now integrated first and the retry starts from its file.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

SAMPLE = "tests/module/board/release/sample_release.py"
PROBLEM = "Task K02 writes this file in the same wave, and it is not integrated yet."
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K02", "title": "Sample", "agent": "test-writer", "depends_on": [], "files": [SAMPLE], "wave": 1},
    {
        "id": "K04",
        "title": "Flow tests",
        "agent": "test-writer",
        "depends_on": [],
        "files": ["tests/module/board/release/release/conftest.py"],
        "wave": 1,
    },
    {
        "id": "K08",
        "title": "Flow",
        "agent": "implementer",
        "depends_on": ["K02", "K04"],
        "files": ["src/a.py"],
        "wave": 2,
    },
]
STAND_IN = "tests/module/board/release/stand_in_host.py"
WITH_STAND_IN: List[Dict[str, JsonValue]] = [
    TASKS[0],
    {"id": "K03", "title": "Stand-in", "agent": "test-writer", "depends_on": [], "files": [STAND_IN], "wave": 1},
    *TASKS[1:],
]


def blocked(file: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": file, "problem": PROBLEM}]}


BLOCKED = blocked(SAMPLE)


class TestSameWaveOwners:
    def run(
        self, tmp_path: Path, test_writer: List[JsonValue], tasks: List[Dict[str, JsonValue]] = TASKS
    ) -> Dict[str, JsonValue]:
        """Run the plan, the test-writers answering ``test_writer`` in turn: the first attempts, then K04's retries."""
        commands = gate_commands(**{"plan.py outline": step([json.dumps(tasks)])})
        return simulate(tmp_path, RUN, commands, {"test-writer": test_writer})

    def order(self, ran: Dict[str, JsonValue]) -> List[str]:
        """Return, in order, each K04 call and each integrate, with the tasks it integrates."""
        calls = ran["calls"]
        assert isinstance(calls, list)
        found: List[str] = []
        for call in calls:
            assert isinstance(call, dict)
            if call.get("label") == "K04 test-writer":
                found.append("K04")
            first = str(call.get("prompt", "")).split("\n")[0]
            if call.get("agentType") == "runner" and "ticket_tree.py integrate" in first:
                command = first.split("ticket_tree.py integrate", 1)[1].split(")", 1)[0]
                found.append("integrate " + " ".join(sorted(part.strip('" ') for part in command.split("--task ")[1:])))
        return found

    def test_the_owner_of_the_blocking_file_is_integrated_before_the_retry(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [DONE, BLOCKED, DONE])
        assert self.order(ran)[:4] == ["K04", "integrate K02", "K04", "integrate K04"]
        result = ran["result"]
        assert isinstance(result, dict)
        assert result.get("stopped", "") == ""
        logs = [str(line) for line in ran["logs"]] if isinstance(ran["logs"], list) else []
        expected = "K02 of this wave own a file that blocks K04: integrated before the retry (L-134)"
        assert any(expected in line for line in logs)

    def test_the_owner_is_integrated_once(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [DONE, BLOCKED, DONE])
        integrated = [entry for entry in self.order(ran) if entry.startswith("integrate") and "K02" in entry]
        assert integrated == ["integrate K02"]

    def test_a_blocker_that_comes_back_once_its_owner_is_integrated_still_ends_the_wave(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [DONE, BLOCKED, BLOCKED])
        assert [c["label"] for c in calls_of(ran, "test-writer")] == [
            "K02 test-writer",
            "K04 test-writer",
            "K04 test-writer",
        ]
        result = ran["result"]
        assert isinstance(result, dict)
        assert result.get("stopped") == "Wave 1: K04 not done after one retry"

    def test_a_retry_blocked_by_another_finished_task_of_the_wave_gets_it_integrated_and_one_more_retry(
        self, tmp_path: Path
    ) -> None:
        ran = self.run(tmp_path, [DONE, DONE, BLOCKED, blocked(STAND_IN), DONE], WITH_STAND_IN)
        assert self.order(ran)[:6] == ["K04", "integrate K02", "K04", "integrate K03", "K04", "integrate K04"]
        result = ran["result"]
        assert isinstance(result, dict)
        assert result.get("stopped", "") == ""
