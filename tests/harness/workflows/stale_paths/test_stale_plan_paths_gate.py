"""The run gate stops on a stale path of the approved plan before prepare and any wave (TKT-3, TKT-11).

T1.12 stopped twice mid-run, each time on a path its plan, approved before its prerequisites merged, read as there:
``T1.06's .../api/http/app_builder.py`` (K25) and the README of the removed ``backend/services/`` (K26).
"""

from __future__ import annotations

from pathlib import Path

from tests.harness.workflows.helpers import RUN, calls_of, gate_commands, simulate, step

STALE = (
    "docs/tickets/T9.99/PLAN.md: K25: its brief reads backend/devops/src/erp_devops/api/http/app_builder.py as "
    "T1.06's, but it does not exist: T1.06 built something else."
)

PREPARE_AFTER_PATHS = '[ "$HS_E_paths" = 0 ]; then echo "HS_STEP=prepare"'


class TestStalePlanPathsGate:
    def test_the_gate_runs_the_check_of_the_plan_s_paths(self, tmp_path: Path) -> None:
        ran = simulate(tmp_path, RUN, gate_commands(), {})
        gate = [c for c in calls_of(ran, "runner") if c["label"] == "gate T9.99"]
        assert "python3 .claude/skills/ticket/scripts/check_plan_paths.py T9.99" in str(gate[0]["prompt"])
        assert "stopped" not in ran["result"]

    def test_a_stale_path_stops_the_run_before_prepare_and_any_wave(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"check_plan_paths.py": step([STALE], 1)})
        ran = simulate(tmp_path, RUN, commands, {})
        result = ran["result"]
        assert result["stopped"] == (
            "PLAN.md names paths that are not in the tree now that its prerequisites are merged (TKT-3)"
        )
        assert result["problems"] == [STALE]
        assert [c["label"] for c in ran["calls"]] == ["gate T9.99"]
        assert PREPARE_AFTER_PATHS in str(ran["calls"][0]["prompt"])

    def test_the_stop_tells_the_person_to_fix_the_plan_and_run_again(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"check_plan_paths.py": step([STALE], 1)})
        text = str(simulate(tmp_path, RUN, commands, {})["result"]["next"])
        assert text.startswith("Nothing was started. Fix the plan in docs/tickets/T9.99/PLAN.md")
        assert "plan.py render --ticket T9.99" in text
        assert "have the person approve the change" in text
        assert "progress.py event --ticket T9.99" in text
        assert text.endswith("then run /ticket-run T9.99 again (TKT-11).")

    def test_a_check_that_prints_but_exits_0_still_stops(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"check_plan_paths.py": step([STALE], 0)})
        assert "stopped" in simulate(tmp_path, RUN, commands, {})["result"]

    def test_with_force_the_stale_paths_are_noted_and_the_run_goes_on(self, tmp_path: Path) -> None:
        commands = gate_commands(**{"check_plan_paths.py": step([STALE], 1)})
        ran = simulate(tmp_path, RUN, commands, {}, args="T9.99 --force")
        assert "stopped" not in ran["result"]
        assert calls_of(ran, "implementer")
        gate = str(calls_of(ran, "runner")[0]["prompt"])
        assert "HS_STEP=prepare" in gate
        assert PREPARE_AFTER_PATHS not in gate
        events = [str(c["prompt"]) for c in calls_of(ran, "runner") if "event --ticket T9.99" in str(c["prompt"])]
        assert any("Started with --force despite stale plan paths" in e for e in events)
