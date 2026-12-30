from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import ClassVar, List

import pytest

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
from tests.e2e.benchmark.score.score import HeadToHeadScore
from tests.e2e.benchmark.session.comparison import PlainSessionComparison
from tests.e2e.benchmark.spread.summary import RunSummary


@pytest.mark.skipif(
    os.environ.get("HSCAFFOLD_BENCHMARK_FULL") != "1",
    reason="The full run is paid: the maintainer sets HSCAFFOLD_BENCHMARK_FULL=1.",
)
@pytest.mark.skipif(
    not os.environ.get("HSCAFFOLD_BENCHMARK_BMAD_VERSION")
    or not os.environ.get("HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION"),
    reason="HSCAFFOLD_BENCHMARK_BMAD_VERSION and HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION are needed.",
)
@pytest.mark.skipif(
    any(shutil.which(program) is None for program in ("claude", "uv", "git")),
    reason="claude, uv and git are needed.",
)
@pytest.mark.timeout(0)
class TestFullRun:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    DEFAULT_RUNS: ClassVar[int] = 2

    def test_the_maintainer_s_run_re_scores_the_three_contenders_and_publishes_the_result(
        self, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        claude = Path(str(shutil.which("claude")))
        install = EngineInstall(self.ROOT, tmp_path_factory.mktemp("install"))
        engine = install.install(install.build())
        catalog = HeadToHeadCatalog()
        versions = {
            "bmad": os.environ["HSCAFFOLD_BENCHMARK_BMAD_VERSION"],
            "openspec": os.environ["HSCAFFOLD_BENCHMARK_OPENSPEC_VERSION"],
            ContenderPlan.SUBJECT: install.version(engine),
            ContenderPlan.BASELINE: "installed",
        }
        plans = [ContenderPlan(contender, versions[contender]) for contender in ContenderPlan.CONTENDERS]
        recorded = os.environ.get("HSCAFFOLD_BENCHMARK_MINUTES")
        minutes = PersonMinutes(catalog.minutes_per_intervention(), Path(recorded) if recorded else None)
        runs: List[List[ContenderMeasures]] = []
        for _ in range(int(os.environ.get("HSCAFFOLD_BENCHMARK_RUNS", str(self.DEFAULT_RUNS)))):
            work = tmp_path_factory.mktemp("work")
            log = work / "usage.jsonl"
            wrapper = tmp_path_factory.mktemp("wrapper")
            AgentWrapper().write(wrapper, claude, log)
            environment = dict(os.environ)
            environment.update(
                {
                    "PATH": f"{wrapper}{os.pathsep}{environment.get('PATH', '')}",
                    "NO_COLOR": "1",
                    "GIT_AUTHOR_NAME": "Head to head",
                    "GIT_AUTHOR_EMAIL": "head-to-head@example.com",
                    "GIT_COMMITTER_NAME": "Head to head",
                    "GIT_COMMITTER_EMAIL": "head-to-head@example.com",
                }
            )
            head_to_head = HeadToHead(catalog, plans, work, environment, engine, minutes, UsageLog(log))
            runs.append(head_to_head.run())
        summary = RunSummary(catalog.model_measures())
        score = HeadToHeadScore(catalog.criteria(), ContenderPlan.CONTENDERS, catalog.tracked())
        matrix = score.score(summary.merged(runs))
        page = ResultPage()
        verdicts = PlainSessionComparison().verdicts(matrix)
        text = page.render(matrix, summary.spreads(runs), summary.unstable(runs), "full", verdicts)
        page.write(text, self.ROOT / "docs" / "head-to-head" / "result.md")
        assert [row.criterion.id for row in matrix.rows] == [criterion.id for criterion in catalog.criteria()]
        assert all(gap.next_step for gap in matrix.gaps)
        assert set(matrix.usage) == set(ContenderPlan.CONTENDERS)
        assert all(tokens > 0 for tokens, _ in matrix.usage.values()), matrix.usage
        assert ClaimCheck(self.ROOT).claims(matrix) == []
