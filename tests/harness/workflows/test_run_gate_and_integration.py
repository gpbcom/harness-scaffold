from __future__ import annotations

import json
from pathlib import Path

from tests.harness.workflows.helpers import RUN, TREE, calls_of, gate_commands, simulate, step


class TestRunGateAndIntegration:
    """LV-P0-04 and LV-P0-05: the gate is one runner step, and the integrator only resolves conflicts."""

    def test_the_gate_is_one_runner_step_with_no_scribe_and_no_integrator(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        gate = [c for c in calls_of(ran, "runner") if c["label"] == "gate T9.99"]
        assert len(gate) == 1
        for command in (
            "check_plan.py T9.99",
            "tickets.py check --ticket T9.99",
            "ticket_tree.py prepare",
        ):
            assert command in str(gate[0]["prompt"]), command
        assert "plan.py outline --ticket T9.99 --parts" in str(gate[0]["prompt"])
        assert "--part 1/" not in str(gate[0]["prompt"])
        assert not [c for c in calls_of(ran, "scribe") if "gate" in str(c["label"])]
        assert calls_of(ran, "integrator") == []
        assert ran["result"]["awaitingReview"] is True

    def test_a_plan_not_approved_stops_before_prepare(self, tmp_path: Path) -> None:
        status = step(["**Plan:** 🟡 Awaiting approval"], 1)
        ran = simulate(tmp_path, RUN, gate_commands(**{"grep -m1": status}), {})
        assert "Plan not approved (**Plan:** 🟡 Awaiting approval)" in ran["result"]["stopped"]
        assert len(ran["calls"]) == 1

    def test_the_gate_says_the_start_rule_is_asked_from_a_run(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        gate = [call for call in ran["calls"] if call["label"] == "gate T9.99"]
        assert "tickets.py check --ticket T9.99 --gate" in str(gate[0]["prompt"])

    def test_the_start_rule_s_exit_code_decides(self, tmp_path: Path) -> None:
        refused = step(["❌ T9.99 waits for T9.98 (prerequisite)."], 1)
        ran = simulate(tmp_path, RUN, gate_commands(**{"tickets.py check": refused}), {})
        assert ran["result"]["stopped"] == "The start rule refuses this ticket for now (TKT-16)"
        assert ran["result"]["problems"] == ["❌ T9.99 waits for T9.98 (prerequisite)."]

    def test_a_finished_ticket_is_routed_to_its_fixup(self, tmp_path: Path) -> None:
        finished = step(
            [
                "❌ T9.99 is already finished: its commit waits in the pull request of feature/tickets. "
                "Fix a red check with ticket_tree.py fixup --ticket T9.99 (L-70)."
            ],
            1,
        )
        ran = simulate(tmp_path, RUN, gate_commands(**{"tickets.py check": finished}), {})
        assert "is finished" in ran["result"]["stopped"]
        assert "ticket_tree.py fixup --ticket T9.99 --subject" in ran["result"]["next"]
        assert "--force" not in ran["result"]["next"]
        assert "ticket_tree.py prepare" not in str(calls_of(ran, "runner")[1:])

    def test_a_failing_plan_check_stops_the_run(self, tmp_path: Path) -> None:
        failing = step(["docs/tickets/T9.99/PLAN.md: task K02: wave 1 is not after K01 in wave 1."], 1)
        ran = simulate(tmp_path, RUN, gate_commands(**{"check_plan.py": failing}), {})
        assert ran["result"]["stopped"] == "PLAN.md fails check_plan.py"

    def test_a_push_approved_after_every_task_is_integrated_skips_the_review(self, tmp_path: Path) -> None:
        commands = gate_commands(
            **{
                "grep -m1": step(["**Plan:** 🟢 Approved", "**Push:** 🟢 Approved"]),
                "ticket_tree.py status": step([json.dumps({"integrated": ["K01", "K02"], "tree": TREE})]),
            }
        )
        answers = {"integrator": {"integrated": [], "blocked": [], "tree": TREE, "pull_request": "https://x/pull/1"}}
        ran = simulate(tmp_path, RUN, commands, answers)
        assert calls_of(ran, "reviewer") == []
        assert [c["label"] for c in calls_of(ran, "integrator")] == ["integrator finish T9.99"]
        assert ran["result"]["published"] is True
        assert "checks.py --ticket T9.99 --push " in str(calls_of(ran, "verifier")[0]["prompt"])

    def test_only_the_push_run_verifies_in_push_mode(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        assert "--push" not in str(calls_of(ran, "verifier")[0]["prompt"])

    def test_an_integration_without_conflict_needs_no_integrator(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        integrations = [c for c in calls_of(ran, "runner") if "ticket_tree.py integrate" in str(c["prompt"])]
        assert len(integrations) == 2
        assert calls_of(ran, "integrator") == []

    def test_a_conflict_goes_to_the_integrator_with_what_integrate_printed(self, tmp_path: Path) -> None:
        conflict = {
            "integrated": [],
            "conflicts": [{"task": "K01", "rejects": ["tests/a.py.rej"]}],
            "remaining": ["K01"],
        }
        commands = gate_commands(**{"ticket_tree.py integrate": step([json.dumps(conflict)], 1)})
        ran = simulate(tmp_path, RUN, commands, {})
        integrator = calls_of(ran, "integrator")
        assert integrator
        prompt = str(integrator[0]["prompt"])
        assert "tests/a.py.rej" in prompt
        assert "ticket_tree.py status --ticket T9.99" in prompt
        assert 'a list "refused"' in prompt

    def test_files_refused_by_integrate_are_logged_as_blocked(self, tmp_path: Path) -> None:
        refused = {
            "integrated": ["K01"],
            "refused": [{"task": "K01", "file": "uv.lock", "owner": "T9.98"}],
            "tree": TREE,
        }
        ran = simulate(tmp_path, RUN, gate_commands(**{"ticket_tree.py integrate": step([json.dumps(refused)])}), {})
        assert any("blocked or refused: uv.lock (owned by T9.98)" in line for line in ran["logs"])
        assert calls_of(ran, "integrator") == []

    def test_the_timings_after_the_work_are_run_by_the_runner(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        assert [c for c in calls_of(ran, "runner") if c["label"] == "timings T9.99"]
        assert not [c for c in calls_of(ran, "scribe") if "(timings)" in str(c["label"])]
