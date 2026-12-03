"""A blocking file no task of the plan owns stops the run at once, naming the file and the plan change (TKT-19, L-44).

In T1.18 the worker of K07 reported ``.github/workflows/agent.yml``, a file no task owns, in ``blocked_by``. The wave
retried K07 unchanged, which failed the same way, and the run stopped with "not done after one retry", naming neither
the file nor the plan change the person had to approve (TKT-11).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict

from pydantic import JsonValue

from tests.harness.workflows.helpers import DONE, RUN, TASKS, calls_of, gate_commands, simulate, step

AGENT_YML = ".github/workflows/agent.yml"
PROBLEM = "The job must pass --role to guard_role.py."


def blocked(*files: str) -> Dict[str, JsonValue]:
    return {**DONE, "status": "blocked", "blocked_by": [{"file": f, "problem": PROBLEM} for f in files]}


class TestUnownedBlockers:
    def test_a_file_no_task_owns_stops_the_wave_without_a_retry(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": blocked(AGENT_YML)})
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer"]
        assert calls_of(ran, "verifier") == []
        assert not [line for line in ran["logs"] if "retrying" in line]

    def test_the_stop_names_the_file_the_task_and_the_problem(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": blocked(AGENT_YML)})
        stopped = str(ran["result"]["stopped"])
        assert stopped.startswith("Wave 2: blocked by file(s) no task of the approved plan owns, not retried (TKT-19)")
        assert f"{AGENT_YML} blocks K02 ({PROBLEM})" in stopped
        assert "after one retry" not in stopped
        assert ran["result"]["blockedBy"] == [{"task": "K02", "file": AGENT_YML, "problem": PROBLEM}]

    def test_next_asks_for_a_plan_change_approved_and_recorded_before_the_re_run(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": blocked(AGENT_YML)})
        text = str(ran["result"]["next"])
        assert f"No task of the approved plan owns {AGENT_YML}." in text
        assert "Change the plan in /main/docs/tickets/T9.99/PLAN.md" in text
        assert "have the person approve the change" in text
        assert "progress.py event --ticket T9.99" in text
        assert "then run /ticket-run T9.99 again (TKT-11)" in text

    def test_the_wave_still_integrates_what_finished_and_records_the_blocker(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": blocked(AGENT_YML)})
        runners = [str(c["prompt"]) for c in calls_of(ran, "runner")]
        assert any("ticket_tree.py integrate" in p for p in runners)
        assert any(f"{AGENT_YML} blocks K02 and no task of the plan owns it" in p for p in runners)

    def test_a_file_an_earlier_wave_owns_still_goes_to_its_owner_before_the_retry(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {"implementer": [blocked("tests/a.py"), DONE]})
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer", "K01 test-writer (fix)"]
        assert [c["label"] for c in calls_of(ran, "implementer")] == ["K02 implementer", "K02 implementer"]
        assert "stopped" not in ran["result"]

    def test_only_the_task_a_file_no_task_owns_blocks_is_held_back(self, tmp_path: Path) -> None:
        third = {"id": "K03", "title": "More", "agent": "implementer", "depends_on": ["K01"], "files": ["src/b.py"]}
        outline = step([json.dumps([*TASKS, {**third, "wave": 2}])])
        answers = {"implementer": [blocked(AGENT_YML), blocked("tests/a.py"), DONE]}
        ran = simulate(tmp_path, RUN, gate_commands(**{"plan.py outline": outline}), answers)
        labels = [c["label"] for c in calls_of(ran, "implementer")]
        assert labels == ["K02 implementer", "K03 implementer", "K03 implementer"]
        stopped = str(ran["result"]["stopped"])
        assert f"{AGENT_YML} blocks K02" in stopped
        assert "K03" not in stopped
