from __future__ import annotations

from pathlib import Path

from hscaffold.module.qa.scenario.run.factory.factory import ScenarioCompileRunFactory
from hscaffold.module.qa.scenario.run.run import ScenarioCompileRun
from tests.module.qa.scenario.run.run.helpers import build_config


class TestScenarioCompileRunFactory:
    def make(self, root: Path) -> ScenarioCompileRunFactory:
        return ScenarioCompileRunFactory(
            build_config(),
            root / "specs",
            root / "manifest.yaml",
            root / "personas",
            root / "scenarios",
            previous_manifest=root / "previous.yaml",
            previous_spec_folder=root / "previous-specs",
            failure_limit_pct=30,
        )

    def test_create_gives_a_run_with_the_arguments_given(self, tmp_path: Path) -> None:
        run = self.make(tmp_path).create()

        assert isinstance(run, ScenarioCompileRun)
        assert run.spec_folder == tmp_path / "specs"
        assert run.manifest_path == tmp_path / "manifest.yaml"
        assert run.personas_folder == tmp_path / "personas"
        assert run.previous_manifest_path == tmp_path / "previous.yaml"
        assert run.previous_spec_folder == tmp_path / "previous-specs"
        assert run.failure_limit_pct == 30

    def test_create_gives_a_run_that_is_not_initialised(self, tmp_path: Path) -> None:
        run = self.make(tmp_path).create()

        assert run.current is None
        assert run.delta is None
        assert run.compilation is None
        assert run.scenarios == []

    def test_each_create_gives_a_new_run(self, tmp_path: Path) -> None:
        factory = self.make(tmp_path)

        assert factory.create() is not factory.create()
