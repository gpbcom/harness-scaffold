from __future__ import annotations

import os
import sys
from pathlib import Path
from typing import Dict, List, Optional

import pytest

from tests.e2e.benchmark.agent.stand_in_agent import StandInAgent
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.agent.wrapper import AgentWrapper
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.step.step import StepRunner


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-ins are shebang scripts.")
class TestStepRunner:
    def _runner(
        self,
        folder: Path,
        values: Optional[Dict[str, str]] = None,
        environment: Optional[Dict[str, str]] = None,
        timeout_s: Optional[int] = None,
    ) -> StepRunner:
        return StepRunner(
            environment if environment is not None else dict(os.environ),
            values if values is not None else {},
            UsageLog(folder / "usage.jsonl"),
            timeout_s,
        )

    def _python(self, code: str, kind: str = "command", interventions: int = 0) -> PlannedCommand:
        return PlannedCommand("build", kind, [sys.executable, "-c", code], interventions)

    def test_the_placeholders_are_replaced_in_each_argument(self, tmp_path: Path) -> None:
        runner = self._runner(tmp_path, values={"project": "/work/reading", "version": "1.2.3"})
        arguments: List[str] = ["tool", "--folder={project}", "tool@{version}", "{project}:{version}"]

        replaced = runner.arguments(PlannedCommand("install", "command", arguments, 0))

        assert replaced == ["tool", "--folder=/work/reading", "tool@1.2.3", "/work/reading:1.2.3"]

    def test_a_placeholder_without_a_value_is_refused_by_its_name(self, tmp_path: Path) -> None:
        runner = self._runner(tmp_path, values={"project": "/work/reading"})

        with pytest.raises(ValueError, match="version"):
            runner.arguments(PlannedCommand("install", "command", ["tool@{version}"], 0))

    def test_a_command_step_records_its_exit_code_output_and_time_with_no_tokens(self, tmp_path: Path) -> None:
        project = tmp_path / "project"
        project.mkdir()
        code = "import os, sys; print(os.getcwd()); print('a failure', file=sys.stderr); sys.exit(3)"

        measured = self._runner(tmp_path).run("bmad", "reading", self._python(code), project)

        assert (measured.contender, measured.sample, measured.step) == ("bmad", "reading", "build")
        assert measured.exit_code == 3
        assert measured.output.splitlines() == [str(project.resolve()), "a failure"]
        assert measured.time_s >= 0
        assert (measured.input_tokens, measured.output_tokens, measured.cost_usd) == (0, 0, 0)

    def test_an_agent_step_records_the_usage_of_the_wrapper_on_the_path(self, tmp_path: Path) -> None:
        for name in ("real", "wrapper", "project"):
            (tmp_path / name).mkdir()
        log = tmp_path / "usage.jsonl"
        log.write_text('{"input_tokens": 5, "output_tokens": 5, "cost_usd": 1.0}\n', encoding="utf-8")
        stand_in = StandInAgent().write(tmp_path / "real")
        AgentWrapper().write(tmp_path / "wrapper", stand_in, log)
        environment = dict(os.environ)
        environment["PATH"] = f"{tmp_path / 'wrapper'}{os.pathsep}{environment['PATH']}"
        command = PlannedCommand("plan", "agent", ["claude", "-p", "plan it"], 0)

        measured = self._runner(tmp_path, environment=environment).run(
            "openspec", "ledger", command, tmp_path / "project"
        )

        assert measured.exit_code == 0, measured.output
        assert (measured.input_tokens, measured.output_tokens) == (1200, 300)
        assert measured.cost_usd == pytest.approx(0.0105)

    def test_the_interventions_of_the_command_are_copied(self, tmp_path: Path) -> None:
        measured = self._runner(tmp_path).run("bmad", "reading", self._python("pass", interventions=3), tmp_path)

        assert measured.interventions == 3

    def test_a_step_that_outlasts_its_timeout_exits_124(self, tmp_path: Path) -> None:
        command = self._python("import time; time.sleep(5)")

        measured = self._runner(tmp_path, timeout_s=1).run("bmad", "reading", command, tmp_path)

        assert measured.exit_code == 124

    def test_a_step_that_times_out_keeps_the_output_so_far(self, tmp_path: Path) -> None:
        command = self._python("import time; print('started', flush=True); time.sleep(30)")

        measured = self._runner(tmp_path, timeout_s=3).run("bmad", "reading", command, tmp_path)

        assert measured.exit_code == 124
        assert "started" in measured.output

    def test_a_program_that_does_not_exist_exits_127(self, tmp_path: Path) -> None:
        command = PlannedCommand("install", "command", ["hscaffold-no-such-program"], 0)

        measured = self._runner(tmp_path).run("bmad", "reading", command, tmp_path)

        assert measured.exit_code == 127
        assert "hscaffold-no-such-program" in measured.output

    def test_a_command_that_reads_its_input_ends_at_once(self, tmp_path: Path) -> None:
        command = self._python("import sys; print(len(sys.stdin.read()))")
        reading_end, writing_end = os.pipe()
        saved = os.dup(0)
        os.dup2(reading_end, 0)
        try:
            measured = self._runner(tmp_path, timeout_s=10).run("bmad", "reading", command, tmp_path)
        finally:
            os.dup2(saved, 0)
            for descriptor in (saved, reading_end, writing_end):
                os.close(descriptor)

        assert measured.exit_code == 0, measured.output
        assert measured.output.strip() == "0"
