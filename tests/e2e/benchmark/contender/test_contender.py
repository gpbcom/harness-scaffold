from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import ClassVar, Dict, List, cast

import pytest
import yaml
from pydantic import JsonValue

from tests.e2e.benchmark.catalog.catalog import HeadToHeadCatalog
from tests.e2e.benchmark.contender.contender import ContenderPlan


class TestContenderPlan:
    VERSION: ClassVar[str] = "0.0.0"
    STEPS: ClassVar[List[str]] = ["plan", "build"]
    SAMPLES: ClassVar[List[str]] = ["new", "existing"]
    ADDITIONS: ClassVar[List[str]] = [
        "T3.28",
        "T3.31",
        "T3.33",
        "T3.34",
        "T3.36",
        "T3.37",
        "T4.12",
        "T5.18",
        "T5.21",
        "T5.22",
        "T5.28",
        "T7.11",
    ]
    DOCUMENT: ClassVar[Dict[str, JsonValue]] = {
        "requires": ["git"],
        "version": ["git", "--version"],
        "steps": {
            "plan": {
                "new": [{"kind": "agent", "run": ["claude", "{brief}"], "interventions": 1}],
                "existing": [],
            },
            "build": {
                "new": [{"kind": "command", "run": ["git", "status"], "interventions": 0}],
                "existing": [],
            },
        },
        "probes": {},
    }

    def _steps(self, document: Dict[str, JsonValue]) -> Dict[str, Dict[str, List[Dict[str, JsonValue]]]]:
        return cast(Dict[str, Dict[str, List[Dict[str, JsonValue]]]], document["steps"])

    def _written(self, folder: Path, document: JsonValue) -> ContenderPlan:
        (folder / "bmad.yaml").write_text(yaml.safe_dump(document, sort_keys=False), encoding="utf-8")
        return ContenderPlan("bmad", self.VERSION, folder)

    @pytest.mark.parametrize("contender", ["bmad", "openspec", "harness-scaffold"])
    def test_every_contender_has_the_same_steps_for_both_samples(self, contender: str) -> None:
        catalog = HeadToHeadCatalog()

        ContenderPlan(contender, self.VERSION).check(catalog.steps(), catalog.samples())

    @pytest.mark.parametrize("sample", ["new", "existing"])
    @pytest.mark.parametrize("step", ["plan", "build", "review"])
    @pytest.mark.parametrize("contender", ["bmad", "openspec", "harness-scaffold"])
    def test_planning_building_and_reviewing_reach_the_ai_tool(self, contender: str, step: str, sample: str) -> None:
        commands = ContenderPlan(contender, self.VERSION).step_commands(step, sample)

        assert "agent" in [command.kind for command in commands]

    @pytest.mark.parametrize("contender", ["bmad", "openspec", "harness-scaffold"])
    def test_every_probe_answers_a_check_of_the_catalogue(self, contender: str) -> None:
        probes = ContenderPlan(contender, self.VERSION).probes()

        assert set(probes) <= set(HeadToHeadCatalog().checks())

    @pytest.mark.parametrize("contender", ["bmad", "openspec"])
    def test_the_version_run_is_an_input_of_another_method(self, contender: str) -> None:
        plan = ContenderPlan(contender, self.VERSION)
        arguments = list(plan.version_command())
        for sample in self.SAMPLES:
            for command in plan.step_commands("install", sample):
                arguments.extend(command.arguments)

        assert any("{version}" in argument for argument in arguments)

    @pytest.mark.parametrize("sample", ["new", "existing"])
    def test_the_engine_is_installed_from_its_package_not_the_source_tree(self, sample: str) -> None:
        commands = ContenderPlan("harness-scaffold", self.VERSION).step_commands("install", sample)
        lines = [" ".join(command.arguments) for command in commands]

        assert any("{engine}" in line for line in lines)
        assert not [line for line in lines if "uv run" in line]

    def test_the_subject_uses_the_additions_of_the_later_phases(self) -> None:
        additions = ContenderPlan("harness-scaffold", self.VERSION).additions()

        assert set(self.ADDITIONS) <= set(additions)

    def test_a_written_plan_gives_the_commands_of_a_step(self, tmp_path: Path) -> None:
        plan = self._written(tmp_path, self.DOCUMENT)
        plan.check(self.STEPS, self.SAMPLES)

        (command,) = plan.step_commands("plan", "new")

        assert command.step == "plan"
        assert command.kind == "agent"
        assert command.arguments == ["claude", "{brief}"]
        assert command.interventions == 1
        assert plan.additions() == []

    def test_a_missing_plan_file_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match=r"bmad\.yaml"):
            ContenderPlan("bmad", self.VERSION, tmp_path)

    def test_a_plan_file_that_is_no_mapping_is_refused(self, tmp_path: Path) -> None:
        with pytest.raises(ValueError, match=r"bmad\.yaml"):
            self._written(tmp_path, ["plan"])

    def test_a_missing_step_is_refused_by_its_name(self, tmp_path: Path) -> None:
        document = deepcopy(self.DOCUMENT)
        del self._steps(document)["build"]
        plan = self._written(tmp_path, document)

        with pytest.raises(ValueError, match="build"):
            plan.check(self.STEPS, self.SAMPLES)

    def test_a_step_without_one_of_the_samples_is_refused_by_its_name(self, tmp_path: Path) -> None:
        document = deepcopy(self.DOCUMENT)
        del self._steps(document)["build"]["existing"]
        plan = self._written(tmp_path, document)

        with pytest.raises(ValueError, match="build"):
            plan.check(self.STEPS, self.SAMPLES)

    def test_an_extra_step_is_refused_by_its_name(self, tmp_path: Path) -> None:
        document = deepcopy(self.DOCUMENT)
        self._steps(document)["deploy"] = {"new": [], "existing": []}
        plan = self._written(tmp_path, document)

        with pytest.raises(ValueError, match="deploy"):
            plan.check(self.STEPS, self.SAMPLES)

    @pytest.mark.parametrize(
        ("key", "value"),
        [
            pytest.param("kind", "wish", id="unknown-kind"),
            pytest.param("interventions", -1, id="negative-interventions"),
        ],
    )
    def test_a_bad_command_is_refused_by_the_name_of_its_step(self, tmp_path: Path, key: str, value: JsonValue) -> None:
        document = deepcopy(self.DOCUMENT)
        self._steps(document)["build"]["new"][0][key] = value

        with pytest.raises(ValueError, match="build"):
            self._written(tmp_path, document).check(self.STEPS, self.SAMPLES)

    @pytest.mark.parametrize(
        ("step", "sample", "named"),
        [
            pytest.param("plan", "legacy", "legacy", id="unknown-sample"),
            pytest.param("deploy", "new", "deploy", id="unknown-step"),
        ],
    )
    def test_the_commands_of_what_the_plan_does_not_hold_are_refused(
        self, tmp_path: Path, step: str, sample: str, named: str
    ) -> None:
        plan = self._written(tmp_path, self.DOCUMENT)

        with pytest.raises(ValueError, match=named):
            plan.step_commands(step, sample)
