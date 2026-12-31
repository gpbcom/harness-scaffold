"""A file inside the ticket's areas is given and retried again before the run stops, and each wave reads its briefs.

Before (TKT-19), a retry blocked again by the file ``adopt`` gave stopped the run for the person. A brief that waits for
a merged ticket stops the run before its wave, not after two refusals (TKT-3).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, calls_of, gate_commands, simulate, step

FILE = "src/b.py"
WAITING = "docs/tickets/T9.99/PLAN.md: task K02: its brief says 'held by T1.01', and T1.01 is done"


def blocked() -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": FILE, "problem": "It calls the old name."}]}


def adopted(*in_areas: str) -> Dict[str, Dict[str, JsonValue]]:
    printed = {"adopted": [{"task": "K02", "file": FILE}], "refused": [], "derived": [], "in_areas": list(in_areas)}
    return gate_commands(**{"ticket_tree.py adopt": step([json.dumps(printed)])})


def runner_prompts(ran: Dict[str, JsonValue]) -> str:
    return "\n".join(str(c["prompt"]) for c in calls_of(ran, "runner"))


class TestAreaFiles:
    def test_a_file_in_the_areas_that_blocks_the_retry_is_given_again(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked(), blocked(), DONE]}
        ran = simulate(tmp_path, RUN, adopted(FILE), answers)
        labels = [c["label"] for c in calls_of(ran, "implementer")]
        assert labels == ["K02 implementer"] * 3
        assert "stopped" not in ran["result"]
        assert "given again to K02" in runner_prompts(ran)
        assert "is yours" in str(calls_of(ran, "implementer")[2]["prompt"])

    def test_it_is_given_again_only_once(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked(), blocked(), blocked(), DONE]}
        ran = simulate(tmp_path, RUN, adopted(FILE), answers)
        assert len(calls_of(ran, "implementer")) == 3
        assert "stopped" in ran["result"]

    def test_a_file_outside_the_areas_is_given_once(self, tmp_path: Path) -> None:
        answers = {"implementer": [blocked(), blocked(), DONE]}
        ran = simulate(tmp_path, RUN, adopted(), answers)
        assert len(calls_of(ran, "implementer")) == 2
        assert "stopped" in ran["result"]

    def test_a_brief_that_waits_for_a_done_ticket_stops_the_run_before_its_wave(self, tmp_path: Path) -> None:
        commands = {"--waits": step([WAITING], 1), **gate_commands()}
        ran = simulate(tmp_path, RUN, commands, {})
        assert calls_of(ran, "implementer") == []
        assert ran["result"]["problems"] == [WAITING]
        assert "waits for a ticket that is already done" in str(ran["result"]["stopped"])
        assert 'check_plan.py T9.99 --waits --task "K02"' in runner_prompts(ran)

    def test_a_wave_whose_briefs_wait_for_nothing_runs(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        assert len(calls_of(ran, "implementer")) == 1
        assert "stopped" not in ran["result"]
