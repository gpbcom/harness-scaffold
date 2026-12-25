"""A task ``status`` lists as changed runs again, and the run says so; one it lists as integrated does not (TKT-11).

In T5.26 (2026-12-25) the re-planned plan reused K01 to K03, integrated under the old plan with no recorded definition:
the re-run skipped them (L-182). ``status`` now lists them under ``changed``, and the run names them before it runs
them again. In T6.13 (2026-12-24) a wording fix of the approved plan ran four tasks again and reset the person's push
approval (L-183): a plan change of prose lists no task as changed, so a push approved after every task is integrated
still goes straight to the push.
"""

from __future__ import annotations

import json
from pathlib import Path

from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, simulate, step

APPROVED_LINES = step(["**Plan:** 🟢 Approved", "**Push:** 🟢 Approved"])


class TestChangedTasks:
    def test_a_changed_task_runs_again_and_the_run_names_it(self, tmp_path: Path) -> None:
        status = step([json.dumps({"integrated": ["K02"], "changed": ["K01"], "tree": TREE})])
        commands = gate_commands(**{"grep -m1": APPROVED_LINES, "ticket_tree.py status": status})
        ran = simulate(tmp_path, RUN, commands, {})
        assert [c["label"] for c in calls_of(ran, "test-writer")] == ["K01 test-writer"]
        assert calls_of(ran, "implementer") == []
        logs = [str(line) for line in ran["logs"]]
        assert any("changed since their integration" in line and "K01" in line for line in logs), logs
        assert not any("Push approved by the person" in line for line in logs)
        assert ran["result"]["awaitingReview"] is True

    def test_a_push_approved_with_no_task_changed_goes_to_the_push(self, tmp_path: Path) -> None:
        status = step([json.dumps({"integrated": ["K01", "K02"], "changed": [], "tree": TREE})])
        commands = gate_commands(**{"grep -m1": APPROVED_LINES, "ticket_tree.py status": status})
        answers = {"integrator": {"integrated": [], "blocked": [], "tree": TREE, "pull_request": "https://x/pull/1"}}
        ran = simulate(tmp_path, RUN, commands, answers)
        assert calls_of(ran, "test-writer") == []
        assert not any("changed since their integration" in str(line) for line in ran["logs"])
        assert ran["result"]["published"] is True
