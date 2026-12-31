from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Dict, List

import pytest
from pydantic import JsonValue

from tests.harness.workflows.helpers import PLAN, RUN, js_constant, js_function

FUNCTIONS = (
    "stepLine",
    "batchLine",
    "parseSteps",
    "verdictOf",
    "unreportedOf",
    "silenceOf",
    "runSteps",
    "garbledOf",
    "taskFlawOf",
    "jsonOf",
)


class TestBatchedSteps:
    """LV-P0-04: every fixed command of one gate runs in one runner step, each verdict still its own exit code."""

    def node(self, workflow: str, code: str) -> str:
        source = "\n".join(
            [js_constant(workflow, name) for name in ("EXIT_MARK", "STEP_MARK", "DONE_MARK")]
            + [js_function(workflow, name) for name in FUNCTIONS]
        )
        result = subprocess.run(["node", "-e", f"{source}\n{code}"], capture_output=True, text=True, check=True)
        return result.stdout

    def run_batch(self, workflow: str, folder: Path, steps: List[Dict[str, JsonValue]]) -> Dict[str, JsonValue]:
        line = self.node(workflow, f"process.stdout.write(batchLine({json.dumps(str(folder))}, {json.dumps(steps)}))")
        shell = subprocess.run(["bash", "-c", line], capture_output=True, text=True, check=False)
        names = [str(s["name"]) for s in steps]
        printed = shell.stdout.splitlines()
        code = f"process.stdout.write(JSON.stringify(parseSteps({json.dumps(printed)}, {json.dumps(names)}, 0)))"
        return json.loads(self.node(workflow, code))

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_each_command_keeps_its_own_output_and_exit_code(self, workflow: str, tmp_path: Path) -> None:
        steps: List[Dict[str, JsonValue]] = [
            {"name": "first", "command": "echo one; echo two >&2"},
            {"name": "second", "command": "echo three; sh -c 'exit 3'"},
            {"name": "third", "command": "pwd"},
        ]
        found = self.run_batch(workflow, tmp_path, steps)
        assert found["first"] == {"exit_code": 0, "output": ["one", "two"]}
        assert found["second"] == {"exit_code": 3, "output": ["three"]}
        assert found["third"] == {"exit_code": 0, "output": [str(tmp_path)]}

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_a_guarded_command_runs_only_when_the_steps_it_names_passed(self, workflow: str, tmp_path: Path) -> None:
        steps: List[Dict[str, JsonValue]] = [
            {"name": "ok", "command": "true"},
            {"name": "bad", "command": "false"},
            {"name": "after_ok", "command": "echo ran", "when": ["ok"]},
            {"name": "after_bad", "command": "touch should-not-exist", "when": ["ok", "bad"]},
        ]
        found = self.run_batch(workflow, tmp_path, steps)
        assert found["after_ok"] == {"exit_code": 0, "output": ["ran"]}
        assert found["after_bad"]["exit_code"] is None
        assert not (tmp_path / "should-not-exist").exists()

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_the_line_prints_its_closing_mark_last_even_after_a_skipped_step(
        self, workflow: str, tmp_path: Path
    ) -> None:
        steps: List[Dict[str, JsonValue]] = [
            {"name": "bad", "command": "false"},
            {"name": "after_bad", "command": "echo never", "when": ["bad"]},
        ]
        line = self.node(workflow, f"process.stdout.write(batchLine({json.dumps(str(tmp_path))}, {json.dumps(steps)}))")
        printed = subprocess.run(["bash", "-c", line], capture_output=True, text=True, check=False).stdout.splitlines()
        assert printed == ["HS_STEP=bad", "HS_EXIT_CODE=bad:1", "HS_DONE"]

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_a_command_whose_marks_are_missing_never_passes(self, workflow: str) -> None:
        lines = ["HS_STEP=plan", "all is well"]
        code = (
            f"const s = parseSteps({json.dumps(lines)}, ['plan', 'start'], 0); "
            "process.stdout.write(JSON.stringify([verdictOf(s.plan, {exit: 0, quiet: false}).passed, "
            "verdictOf(s.start, {exit: 0, quiet: false}).passed]))"
        )
        assert json.loads(self.node(workflow, code)) == [False, False]

    @pytest.mark.parametrize("workflow", [RUN, PLAN])
    def test_a_quiet_check_fails_on_any_line_it_prints(self, workflow: str) -> None:
        lines = ["HS_STEP=plan", "PLAN.md: a problem.", "HS_EXIT_CODE=plan:0"]
        code = (
            f"const s = parseSteps({json.dumps(lines)}, ['plan'], 0); "
            "process.stdout.write(JSON.stringify(verdictOf(s.plan, {exit: 0, quiet: true})))"
        )
        assert json.loads(self.node(workflow, code)) == {
            "passed": False,
            "problems": ["PLAN.md: a problem."],
            "exit_code": 0,
        }

    def test_both_workflows_share_the_same_runner_helpers(self) -> None:
        for name in FUNCTIONS:
            assert js_function(RUN, name) == js_function(PLAN, name), name
