from __future__ import annotations

import os
import shutil
import sys
from itertools import product
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar, Dict, List, Tuple

import pytest

from tests.e2e.benchmark.agent.stand_in_agent import StandInAgent
from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.agent.wrapper import AgentWrapper
from tests.e2e.benchmark.catalog.catalog import HeadToHeadCatalog
from tests.e2e.benchmark.claim.claim import ClaimCheck
from tests.e2e.benchmark.contender.contender import ContenderPlan
from tests.e2e.benchmark.install.install import EngineInstall
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.measure.minute import PersonMinutes
from tests.e2e.benchmark.page.page import ResultPage
from tests.e2e.benchmark.run.run import HeadToHead
from tests.e2e.benchmark.score.matrix import ScoreMatrix
from tests.e2e.benchmark.score.score import HeadToHeadScore
from tests.e2e.benchmark.spread.summary import RunSummary


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-in agent and its wrapper are shebang scripts.")
@pytest.mark.skipif(shutil.which("uv") is None or shutil.which("git") is None, reason="uv and git are needed.")
@pytest.mark.timeout(1200)
class TestHeadToHead:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    RUNS: ClassVar[int] = 2
    INSTALL_STEP: ClassVar[str] = "install"
    TOKENS_PER_CALL: ClassVar[int] = 1500
    REACHED_MARKER: ClassVar[str] = "total_cost_usd"
    AUTHOR: ClassVar[str] = "Head to head"
    EMAIL: ClassVar[str] = "head-to-head@example.com"

    @classmethod
    def _environment(cls, wrapper: Path, home: Path) -> Dict[str, str]:
        environment = dict(os.environ)
        environment.update(
            {
                "PATH": f"{wrapper}{os.pathsep}{environment.get('PATH', '')}",
                "HOME": str(home),
                "USERPROFILE": str(home),
                "NO_COLOR": "1",
                "GIT_AUTHOR_NAME": cls.AUTHOR,
                "GIT_AUTHOR_EMAIL": cls.EMAIL,
                "GIT_COMMITTER_NAME": cls.AUTHOR,
                "GIT_COMMITTER_EMAIL": cls.EMAIL,
            }
        )
        return environment

    @pytest.fixture(scope="class")
    @classmethod
    def outcome(cls, tmp_path_factory: pytest.TempPathFactory) -> SimpleNamespace:
        install_work = tmp_path_factory.mktemp("install")
        install = EngineInstall(cls.ROOT, install_work)
        engine = install.install(install.build())
        version = install.version(engine)
        stand_in = StandInAgent().write(tmp_path_factory.mktemp("stand-in"))
        home = tmp_path_factory.mktemp("home")
        catalog = HeadToHeadCatalog()
        plan = ContenderPlan(ContenderPlan.SUBJECT, version)
        runs: List[List[ContenderMeasures]] = []
        logs: List[UsageLog] = []
        for _ in range(cls.RUNS):
            work = tmp_path_factory.mktemp("work")
            log = work / "usage.jsonl"
            wrapper = tmp_path_factory.mktemp("wrapper")
            AgentWrapper().write(wrapper, stand_in, log)
            usage = UsageLog(log)
            head_to_head = HeadToHead(
                catalog,
                [plan],
                work,
                cls._environment(wrapper, home),
                engine,
                PersonMinutes(catalog.minutes_per_intervention()),
                usage,
            )
            runs.append(head_to_head.run())
            logs.append(usage)
        return SimpleNamespace(
            catalog=catalog,
            plan=plan,
            engine=engine,
            install_work=install_work,
            version=version,
            runs=runs,
            logs=logs,
        )

    @pytest.fixture(scope="class")
    @classmethod
    def matrix(cls, outcome: SimpleNamespace) -> ScoreMatrix:
        catalog: HeadToHeadCatalog = outcome.catalog
        merged = RunSummary(catalog.model_measures()).merged(outcome.runs)
        score = HeadToHeadScore(catalog.criteria(), ContenderPlan.CONTENDERS, catalog.tracked())
        return score.score(merged)

    def test_each_sample_is_taken_through_the_steps_of_the_catalogue_in_order(self, outcome: SimpleNamespace) -> None:
        for measures_of_a_run in outcome.runs:
            assert [measures.sample for measures in measures_of_a_run] == outcome.catalog.samples()
            for measures in measures_of_a_run:
                expected = [
                    step for step in outcome.catalog.steps() for _ in outcome.plan.step_commands(step, measures.sample)
                ]
                assert measures.contender == ContenderPlan.SUBJECT
                assert [measured.step for measured in measures.steps] == expected

    def test_the_version_recorded_is_the_installed_engine_s(self, outcome: SimpleNamespace) -> None:
        for measures_of_a_run in outcome.runs:
            for measures in measures_of_a_run:
                assert outcome.version in measures.version

    def test_the_engine_run_is_the_script_installed_from_the_wheel(self, outcome: SimpleNamespace) -> None:
        assert outcome.engine.is_relative_to(outcome.install_work)
        assert not outcome.engine.is_relative_to(self.ROOT / ".venv")
        for measures_of_a_run in outcome.runs:
            for measures in measures_of_a_run:
                installed = [step for step in measures.steps if step.step == self.INSTALL_STEP]
                assert installed
                assert any(outcome.version in step.output for step in installed)

    def test_the_engine_installs_on_both_samples(self, outcome: SimpleNamespace) -> None:
        for measures_of_a_run in outcome.runs:
            for measures in measures_of_a_run:
                installed = [step for step in measures.steps if step.step == self.INSTALL_STEP]
                assert installed
                assert all(step.exit_code == 0 for step in installed), [step.output for step in installed]

    def test_every_measure_and_check_of_the_catalogue_is_measured_for_each_sample(
        self, outcome: SimpleNamespace
    ) -> None:
        names = set(outcome.catalog.measures()) | set(outcome.catalog.checks())
        for measures_of_a_run in outcome.runs:
            for measures in measures_of_a_run:
                assert names <= set(measures.values), names - set(measures.values)

    def test_the_tokens_and_cost_are_what_the_usage_log_holds(self, outcome: SimpleNamespace) -> None:
        for measures_of_a_run, log in zip(outcome.runs, outcome.logs, strict=True):
            for measures in measures_of_a_run:
                tokens = sum(step.input_tokens + step.output_tokens for step in measures.steps)
                reached = [step for step in measures.steps if self.REACHED_MARKER in step.output]
                assert measures.values["tokens"] == tokens
                assert measures.values["cost-usd"] == pytest.approx(sum(step.cost_usd for step in measures.steps))
                assert tokens % self.TOKENS_PER_CALL == 0
                assert tokens >= self.TOKENS_PER_CALL * len(reached)
            input_tokens, output_tokens, cost_usd = log.since(0)
            assert sum(measures.values["tokens"] for measures in measures_of_a_run) == input_tokens + output_tokens
            assert sum(measures.values["cost-usd"] for measures in measures_of_a_run) == pytest.approx(cost_usd)

    def test_two_runs_on_the_same_versions_give_the_same_deterministic_measures(self, outcome: SimpleNamespace) -> None:
        summary = RunSummary(outcome.catalog.model_measures())
        assert summary.unstable(outcome.runs) == []

    def test_each_model_measure_of_each_sample_has_its_spread_over_the_two_runs(self, outcome: SimpleNamespace) -> None:
        spreads = RunSummary(outcome.catalog.model_measures()).spreads(outcome.runs)
        rows: List[Tuple[str, str]] = [(spread.sample, spread.measure) for spread in spreads]
        expected = list(product(outcome.catalog.samples(), outcome.catalog.model_measures()))
        assert sorted(rows) == sorted(expected)
        assert all(spread.runs == self.RUNS for spread in spreads)

    def test_the_contenders_that_were_not_run_are_not_measured(self, matrix: ScoreMatrix) -> None:
        for row in matrix.rows:
            for contender in ContenderPlan.CONTENDERS:
                if contender != ContenderPlan.SUBJECT:
                    assert row.values.get(contender) is None

    def test_every_criterion_the_engine_does_not_strictly_win_is_a_gap_with_its_next_step(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix
    ) -> None:
        criteria = outcome.catalog.criteria()
        next_steps = {criterion.id: criterion.next_step for criterion in criteria}
        assert [row.criterion.id for row in matrix.rows] == [criterion.id for criterion in criteria]
        assert [gap.criterion_id for gap in matrix.gaps] == [criterion.id for criterion in criteria]
        for gap in matrix.gaps:
            assert gap.reason == "not-measured"
            assert gap.next_step == next_steps[gap.criterion_id]

    def test_community_and_maturity_are_tracked_and_never_scored(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix
    ) -> None:
        tracked = outcome.catalog.tracked()
        assert matrix.tracked == tracked
        for row in matrix.rows:
            assert row.criterion.id not in tracked
            assert row.criterion.measure not in tracked

    def test_the_stand_in_result_page_makes_no_claim(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix, tmp_path: Path
    ) -> None:
        summary = RunSummary(outcome.catalog.model_measures())
        page = ResultPage()
        text = page.render(matrix, summary.spreads(outcome.runs), summary.unstable(outcome.runs), "stand-in")
        target = page.write(text, tmp_path / "docs" / "head-to-head" / "result.md")
        check = ClaimCheck(tmp_path)
        assert target in check.pages()
        assert check.claims(matrix) == []
