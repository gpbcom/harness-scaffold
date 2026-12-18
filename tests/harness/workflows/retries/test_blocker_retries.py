"""The retry budget of a wave follows the files that block a task, not the task (TKT-19, L-107).

In T6.05 (2026-12-18) K21 was blocked by a test of an earlier task, whose owner fixed it; the retry was then blocked by
``survey.py``, a real bug of another earlier task. The wave had spent its one retry, so the run stopped with "K21 not
done after one retry", and the owner of ``survey.py`` never heard of it. A file whose owner was not asked in the wave
now goes to that owner before one more retry; a blocker that comes back, a loop, a file no task owns or the bound of
``MAX_WAVE_RETRIES`` still ends the wave.

In T9.14 (2026-12-18, L-118) K17's retry was blocked again by ``test_default.py``, already fixed once in the wave but
now with another problem, and by a new ``conftest.py``: the file already asked ended the wave, and its owner never heard
of the new problem. A file asked again with a problem its owner was not sent goes back to it too; the same problem,
whatever its case or spacing, still ends the wave.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Tuple

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

PROBLEM = "The call does not match the brief's pinned interface."
UNOWNED = ".github/workflows/agent.yml"
FIXED = DONE
TASKS: List[Dict[str, JsonValue]] = [
    {"id": "K01", "title": "Tests", "agent": "test-writer", "depends_on": [], "files": ["tests/a.py"], "wave": 1},
    {
        "id": "K03",
        "title": "Survey",
        "agent": "implementer",
        "depends_on": [],
        "files": ["src/b.py", "src/c.py", "src/d.py"],
        "wave": 1,
    },
    {
        "id": "K02",
        "title": "Prune",
        "agent": "implementer",
        "depends_on": ["K01", "K03"],
        "files": ["src/a.py"],
        "wave": 2,
    },
]


FLAKY = "The test fails under pytest-xdist: it reads a module-level cache that another worker fills."


def blocked(file: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": file, "problem": PROBLEM}]}


def blocked_by(*blockers: Tuple[str, str]) -> Dict[str, JsonValue]:
    return {
        **DONE,
        "status": "blocked",
        "blocked_by": [{"file": file, "problem": problem} for file, problem in blockers],
    }


class TestBlockerRetries:
    def run(self, tmp_path: Path, implementer: List[JsonValue]) -> Dict[str, JsonValue]:
        """Run the plan, the implementer answering ``implementer`` in turn: K03 first, then K02 and K03's fixes."""
        commands = gate_commands(**{"plan.py outline": step([json.dumps(TASKS)])})
        return simulate(tmp_path, RUN, commands, {"implementer": [DONE, *implementer]})

    def labels(self, ran: Dict[str, JsonValue]) -> List[str]:
        return [str(c["label"]) for c in calls_of(ran, "implementer") + calls_of(ran, "test-writer")]

    def logs(self, ran: Dict[str, JsonValue]) -> List[str]:
        found = ran["logs"]
        assert isinstance(found, list)
        return [str(line) for line in found]

    def stopped(self, ran: Dict[str, JsonValue]) -> str:
        result = ran["result"]
        assert isinstance(result, dict)
        return str(result.get("stopped", ""))

    def test_a_new_blocker_after_a_fix_goes_to_its_owner_before_one_more_retry(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [blocked("tests/a.py"), blocked("src/b.py"), FIXED, DONE])
        assert self.labels(ran) == [
            "K03 implementer",
            "K02 implementer",
            "K02 implementer",
            "K03 implementer (fix)",
            "K02 implementer",
            "K01 test-writer",
            "K01 test-writer (fix)",
        ]
        assert self.stopped(ran) == ""
        expected = (
            "K02 now blocked by src/b.py, whose owner was not asked in this wave: sent to it, then one more retry"
        )
        assert any(expected in line for line in self.logs(ran))

    def test_the_same_blocker_coming_back_still_ends_the_wave(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [blocked("tests/a.py"), blocked("tests/a.py")])
        assert self.labels(ran) == [
            "K03 implementer",
            "K02 implementer",
            "K02 implementer",
            "K01 test-writer",
            "K01 test-writer (fix)",
        ]
        assert self.stopped(ran) == "Wave 2: K02 not done after one retry"

    def test_a_loop_back_to_a_file_already_fixed_ends_the_wave(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [blocked("tests/a.py"), blocked("src/b.py"), FIXED, blocked("tests/a.py")])
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer", "K01 test-writer (fix)"]
        assert len(calls_of(ran, "implementer")) == 5
        assert self.stopped(ran) == "Wave 2: K02 not done after 2 retries"

    def test_a_new_file_no_task_owns_ends_the_wave(self, tmp_path: Path) -> None:
        ran = self.run(tmp_path, [blocked("tests/a.py"), blocked(UNOWNED)])
        assert len(calls_of(ran, "implementer")) == 3
        assert self.stopped(ran) == "Wave 2: K02 not done after one retry"

    def test_the_retries_of_a_wave_are_bounded(self, tmp_path: Path) -> None:
        survey, listing, table = (blocked(f) for f in ("src/b.py", "src/c.py", "src/d.py"))
        ran = self.run(tmp_path, [blocked("tests/a.py"), survey, FIXED, listing, FIXED, table])
        fixes = [call["label"] for call in calls_of(ran, "implementer") if "(fix)" in str(call["label"])]
        assert fixes == ["K03 implementer (fix)", "K03 implementer (fix)"]
        assert self.stopped(ran) == "Wave 2: K02 not done after 3 retries"
        bound = "K02 still blocked after 3 retries, the bound of a wave (L-107)"
        assert any(bound in line for line in self.logs(ran))

    def test_a_blocker_that_comes_back_with_a_new_problem_goes_to_its_owner_again(self, tmp_path: Path) -> None:
        again = blocked_by(("tests/a.py", FLAKY), ("src/b.py", PROBLEM))
        ran = self.run(tmp_path, [blocked("tests/a.py"), again, FIXED, DONE])
        assert self.labels(ran) == [
            "K03 implementer",
            "K02 implementer",
            "K02 implementer",
            "K03 implementer (fix)",
            "K02 implementer",
            "K01 test-writer",
            "K01 test-writer (fix)",
            "K01 test-writer (fix)",
        ]
        assert self.stopped(ran) == ""
        fixes = [str(call["prompt"]) for call in calls_of(ran, "test-writer") if "(fix)" in str(call["label"])]
        assert PROBLEM in fixes[0]
        assert FLAKY not in fixes[0]
        assert FLAKY in fixes[1]
        assert PROBLEM not in fixes[1]
        expected = "K02 blocked again by tests/a.py, with a problem its owner was not asked to fix in this wave"
        assert any(expected in line for line in self.logs(ran))

    def test_the_same_problem_in_another_case_or_spacing_still_ends_the_wave(self, tmp_path: Path) -> None:
        same = blocked_by(("tests/a.py", "  " + PROBLEM.upper().replace(" ", "   ").rstrip(".")))
        ran = self.run(tmp_path, [blocked("tests/a.py"), same])
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer", "K01 test-writer (fix)"]
        assert self.stopped(ran) == "Wave 2: K02 not done after one retry"
