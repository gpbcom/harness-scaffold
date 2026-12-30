from __future__ import annotations

from typing import ClassVar, Dict, List, cast

import pytest

from hscaffold.core.config.app.file import AppConfigFile
from tests.e2e.benchmark.catalog.catalog import HeadToHeadCatalog
from tests.e2e.benchmark.contender.command import PlannedCommand
from tests.e2e.benchmark.contender.contender import ContenderPlan


class TestPlainSessionPlan:
    CONTENDER: ClassVar[str] = "plain-session"
    VERSION: ClassVar[str] = "0.0.0"
    SAMPLES: ClassVar[List[str]] = ["new", "existing"]
    AGENT_STEPS: ClassVar[List[str]] = ["specify", "plan", "build", "review", "merge"]

    def _plan(self) -> ContenderPlan:
        return ContenderPlan(self.CONTENDER, self.VERSION)

    def _commands(self) -> List[PlannedCommand]:
        plan = self._plan()
        return [
            command
            for step in HeadToHeadCatalog().steps()
            for sample in self.SAMPLES
            for command in plan.step_commands(step, sample)
        ]

    def _strong_tier(self) -> str:
        provider = cast(Dict[str, Dict[str, str]], AppConfigFile().section("model-catalog", "anthropic"))
        return provider["tiers"]["strong"]

    def test_the_plan_takes_both_samples_through_the_steps_of_the_catalogue(self) -> None:
        catalog = HeadToHeadCatalog()

        self._plan().check(catalog.steps(), catalog.samples())

    def test_the_baseline_and_the_subject_are_contenders(self) -> None:
        assert ContenderPlan.BASELINE == self.CONTENDER
        assert ContenderPlan.BASELINE in ContenderPlan.CONTENDERS
        assert ContenderPlan.SUBJECT in ContenderPlan.CONTENDERS

    @pytest.mark.parametrize("sample", SAMPLES)
    def test_setting_up_runs_nothing(self, sample: str) -> None:
        assert self._plan().step_commands("set-up", sample) == []

    @pytest.mark.parametrize("sample", SAMPLES)
    @pytest.mark.parametrize("step", AGENT_STEPS)
    def test_each_step_of_the_work_is_one_agent_call_on_the_brief(self, step: str, sample: str) -> None:
        (command,) = self._plan().step_commands(step, sample)

        assert command.kind == "agent"
        assert any("{brief}" in argument for argument in command.arguments)

    def test_every_agent_call_uses_the_strong_tier(self) -> None:
        agents = [command for command in self._commands() if command.kind == "agent"]

        assert agents
        for command in agents:
            assert command.arguments[command.arguments.index("--model") + 1] == self._strong_tier()

    def test_no_argument_names_the_engine_or_the_plan_folder(self) -> None:
        arguments = [argument for command in self._commands() for argument in command.arguments]

        assert arguments
        assert not [argument for argument in arguments if "{engine}" in argument or "{plan}" in argument]

    def test_the_plain_session_has_no_probe_and_uses_no_addition(self) -> None:
        plan = self._plan()

        assert plan.probes() == {}
        assert plan.additions() == []
