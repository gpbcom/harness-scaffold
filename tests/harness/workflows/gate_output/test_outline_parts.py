from __future__ import annotations

# Standard library imports
import json
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, STEPS, TASKS, calls_of, gate_commands, simulate, step


class TestOutlineParts:
    """TKT-7: the run reads the plan outline in three slices, each in its own runner call, never inside the gate.

    T1.44's outline of 83 tasks was a 28.6 KB line: the gate's haiku runner summed it up in place of copying it, and the
    run stopped three times on "The plan outline or the integrated tasks could not be read".
    """

    def outline_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [c for c in calls_of(ran, "runner") if "plan.py outline" in str(c["prompt"])]

    def sliced(self, **parts: Dict[str, JsonValue]) -> STEPS:
        commands = {key: value for key, value in gate_commands().items() if key != "plan.py outline"}
        commands.update(parts)
        commands["plan.py outline"] = step([json.dumps(TASKS)])
        return commands

    def test_the_outline_is_read_in_three_runner_calls_after_the_gate(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        calls = self.outline_calls(ran)
        assert [c["label"] for c in calls] == [f"outline {n}/3 T9.99" for n in (1, 2, 3)]
        for n, call in enumerate(calls, start=1):
            assert f"--part {n}/3" in str(call["prompt"])
        assert ran["result"]["awaitingReview"] is True

    def test_the_slices_are_joined_into_the_whole_graph(self, tmp_path: Path) -> None:
        third = {
            "id": "K03",
            "title": "Docs",
            "agent": "doc-writer",
            "depends_on": ["K02"],
            "files": ["d.md"],
            "wave": 3,
        }
        commands = self.sliced(
            **{
                "--part 1/3": step([json.dumps(TASKS[:1])]),
                "--part 2/3": step([json.dumps(TASKS[1:])]),
                "--part 3/3": step([json.dumps([third])]),
            }
        )
        ran = simulate(tmp_path, RUN, commands, {})
        labels = [str(c["label"]) for kind in ("test-writer", "implementer", "doc-writer") for c in calls_of(ran, kind)]
        assert labels == ["K01 test-writer", "K02 implementer", "K03 doc-writer"]

    def test_a_slice_that_cannot_be_read_stops_the_run_before_any_wave(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.sliced(**{"--part 2/3": step(["PLAN.md: no json block"], 1)}), {})
        assert ran["result"]["stopped"] == "The plan outline or the integrated tasks could not be read"
        assert "PLAN.md: no json block" in ran["result"]["problems"]
        assert calls_of(ran, "implementer") == []
