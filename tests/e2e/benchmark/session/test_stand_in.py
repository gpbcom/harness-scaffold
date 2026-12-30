from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from types import SimpleNamespace
from typing import ClassVar, Dict, List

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
from tests.e2e.benchmark.session.comparison import PlainSessionComparison
from tests.e2e.benchmark.spread.summary import RunSummary


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-in agent and its wrapper are shebang scripts.")
@pytest.mark.skipif(shutil.which("uv") is None or shutil.which("git") is None, reason="uv and git are needed.")
@pytest.mark.timeout(1200)
class TestPlainSessionStandIn:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[4]
    RUNS: ClassVar[int] = 2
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
        install = EngineInstall(cls.ROOT, tmp_path_factory.mktemp("install"))
        engine = install.install(install.build())
        stand_in = StandInAgent().write(tmp_path_factory.mktemp("stand-in"))
        home = tmp_path_factory.mktemp("home")
        catalog = HeadToHeadCatalog()
        plans = [
            ContenderPlan(ContenderPlan.SUBJECT, install.version(engine)),
            ContenderPlan(ContenderPlan.BASELINE, "installed"),
        ]
        runs: List[List[ContenderMeasures]] = []
        for _ in range(cls.RUNS):
            work = tmp_path_factory.mktemp("work")
            log = work / "usage.jsonl"
            wrapper = tmp_path_factory.mktemp("wrapper")
            AgentWrapper().write(wrapper, stand_in, log)
            head_to_head = HeadToHead(
                catalog,
                plans,
                work,
                cls._environment(wrapper, home),
                engine,
                PersonMinutes(catalog.minutes_per_intervention()),
                UsageLog(log),
            )
            runs.append(head_to_head.run())
        return SimpleNamespace(catalog=catalog, plans=plans, runs=runs)

    @pytest.fixture(scope="class")
    @classmethod
    def matrix(cls, outcome: SimpleNamespace) -> ScoreMatrix:
        catalog: HeadToHeadCatalog = outcome.catalog
        merged = RunSummary(catalog.model_measures()).merged(outcome.runs)
        score = HeadToHeadScore(catalog.criteria(), ContenderPlan.CONTENDERS, catalog.tracked())
        return score.score(merged)

    def _text(self, outcome: SimpleNamespace, matrix: ScoreMatrix) -> str:
        summary = RunSummary(outcome.catalog.model_measures())
        verdicts = PlainSessionComparison().verdicts(matrix)
        return ResultPage().render(
            matrix, summary.spreads(outcome.runs), summary.unstable(outcome.runs), "stand-in", verdicts
        )

    def test_both_contenders_are_measured_on_every_measure_and_check_for_both_samples(
        self, outcome: SimpleNamespace
    ) -> None:
        names = set(outcome.catalog.measures()) | set(outcome.catalog.checks())
        pairs = [
            (contender, sample)
            for contender in (ContenderPlan.SUBJECT, ContenderPlan.BASELINE)
            for sample in outcome.catalog.samples()
        ]
        for measures_of_a_run in outcome.runs:
            assert [(measures.contender, measures.sample) for measures in measures_of_a_run] == pairs
            for measures in measures_of_a_run:
                assert names <= set(measures.values), names - set(measures.values)

    def test_the_plain_session_never_installs_the_engine(self, outcome: SimpleNamespace) -> None:
        plan: ContenderPlan = outcome.plans[1]
        for measures_of_a_run in outcome.runs:
            for measures in measures_of_a_run:
                if measures.contender != ContenderPlan.BASELINE:
                    continue
                expected = [step for step in outcome.catalog.steps() for _ in plan.step_commands(step, measures.sample)]
                assert [measured.step for measured in measures.steps] == expected
                installed = [step for step in measures.steps if step.step == "install"]
                assert [step.output.strip() for step in installed] == [StandInAgent.RESULT]

    def test_every_criterion_has_its_verdict_against_the_plain_session(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix
    ) -> None:
        verdicts = PlainSessionComparison().verdicts(matrix)

        assert [verdict.criterion_id for verdict in verdicts] == [
            criterion.id for criterion in outcome.catalog.criteria()
        ]
        assert all(verdict.beaten is not None for verdict in verdicts)

    def test_the_result_page_has_one_row_per_criterion_against_the_plain_session(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix
    ) -> None:
        text = self._text(outcome, matrix)

        section = text.split(f"\n{ResultPage.PLAIN_SESSION_SECTION}\n", 1)[1].split("\n## ", 1)[0]
        rows = [line for line in section.splitlines() if line.startswith("|")]

        assert len(rows) == 2 + len(outcome.catalog.criteria())

    def test_the_stand_in_result_page_makes_no_claim(
        self, outcome: SimpleNamespace, matrix: ScoreMatrix, tmp_path: Path
    ) -> None:
        page = ResultPage()
        target = page.write(self._text(outcome, matrix), tmp_path / "docs" / "head-to-head" / "result.md")
        check = ClaimCheck(tmp_path)

        assert target in check.pages()
        assert check.claims(matrix) == []
