from __future__ import annotations

# Standard library imports
import json
import re
from pathlib import Path
from typing import Dict, List

# Third-party imports
from pydantic import JsonValue

# First-party imports
from tests.harness.workflows.helpers import RUN, STEPS, TASKS, calls_of, gate_commands, simulate, step

THIRD: Dict[str, JsonValue] = {
    "id": "K03",
    "title": "Docs",
    "agent": "doc-writer",
    "depends_on": ["K02"],
    "files": ["d.md"],
    "wave": 3,
}
NOT_READ = "The plan outline or the integrated tasks could not be read"


class TestOutlineParts:
    """TKT-7: the gate reads how many parts the outline has, and the run reads that many, each in its own runner call.

    T1.44's outline of 83 tasks was a 28.6 KB line, and T7.05's 117 tasks gave three parts of 22.5 KB to 29.0 KB: their
    haiku runners summed them up in place of copying them, and the runs stopped on "The plan outline or the integrated
    tasks could not be read". The parts are cut by size (``plan.py outline --parts``), so their number follows the plan.
    """

    def outline_calls(self, ran: Dict[str, JsonValue]) -> List[Dict[str, JsonValue]]:
        return [c for c in calls_of(ran, "runner") if str(c["label"]).startswith("outline")]

    def sliced(self, count: str, **parts: Dict[str, JsonValue]) -> STEPS:
        commands = {key: value for key, value in gate_commands().items() if key != "plan.py outline"}
        commands.update({"--parts": step([count]), **parts})
        commands["plan.py outline"] = step([json.dumps(TASKS)])
        return commands

    def test_the_gate_reads_only_the_number_of_parts(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        gate = [c for c in calls_of(ran, "runner") if c["label"] == "gate T9.99"]
        assert "plan.py outline --ticket T9.99 --parts" in str(gate[0]["prompt"])
        assert not re.search(r"--part \d", str(gate[0]["prompt"]))

    def test_the_run_reads_as_many_parts_as_the_gate_counted(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.sliced("4"), {})
        calls = self.outline_calls(ran)
        assert [c["label"] for c in calls] == [f"outline {n}/4 T9.99" for n in (1, 2, 3, 4)]
        for n, call in enumerate(calls, start=1):
            assert f"plan.py outline --ticket T9.99 --part {n}/4" in str(call["prompt"])
        assert ran["result"]["awaitingReview"] is True

    def test_one_part_is_one_runner_call(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        assert [c["label"] for c in self.outline_calls(ran)] == ["outline 1/1 T9.99"]
        assert ran["result"]["awaitingReview"] is True

    def test_the_parts_are_joined_into_the_whole_graph(self, tmp_path: Path) -> None:
        commands = self.sliced(
            "3",
            **{
                "--part 1/3": step([json.dumps(TASKS[:1])]),
                "--part 2/3": step([json.dumps(TASKS[1:])]),
                "--part 3/3": step([json.dumps([THIRD])]),
            },
        )
        ran = simulate(tmp_path, RUN, commands, {})
        labels = [str(c["label"]) for kind in ("test-writer", "implementer", "doc-writer") for c in calls_of(ran, kind)]
        assert labels == ["K01 test-writer", "K02 implementer", "K03 doc-writer"]

    def test_a_part_that_cannot_be_read_stops_the_run_before_any_wave(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.sliced("3", **{"--part 2/3": step(["PLAN.md: no json block"], 1)}), {})
        assert ran["result"]["stopped"] == NOT_READ
        assert "PLAN.md: no json block" in ran["result"]["problems"]
        assert calls_of(ran, "implementer") == []

    def test_a_count_that_cannot_be_read_stops_the_run_before_any_part(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, self.sliced("[the number of parts]"), {})
        assert ran["result"]["stopped"] == NOT_READ
        assert "[the number of parts]" in ran["result"]["problems"]
        assert self.outline_calls(ran) == []
        assert calls_of(ran, "test-writer") == []

    def test_a_failed_count_stops_the_run_with_what_it_printed(self, tmp_path: Path) -> None:
        commands = self.sliced("1")
        commands["--parts"] = step(["docs/tickets/T9.99/PLAN.md: no json block"], 1)
        ran = simulate(tmp_path, RUN, commands, {})
        assert ran["result"]["stopped"] == NOT_READ
        assert "docs/tickets/T9.99/PLAN.md: no json block" in ran["result"]["problems"]
        assert self.outline_calls(ran) == []
