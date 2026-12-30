from __future__ import annotations

import os
import shutil
from pathlib import Path
from typing import ClassVar, Dict, List

import pytest

from tests.e2e.benchmark.agent.usage import UsageLog
from tests.e2e.benchmark.agent.wrapper import AgentWrapper
from tests.e2e.benchmark.install.install import EngineInstall
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.baseline.baseline import ReplayBaseline
from tests.e2e.replay.baseline.record import BaselineRecord
from tests.e2e.replay.catalog.catalog import ReplayCatalog
from tests.e2e.replay.comparison.comparison import ReplayComparison
from tests.e2e.replay.reference.suite import ReferenceSuite
from tests.e2e.replay.result.page import ReplayPage
from tests.e2e.replay.run.run import ReplayRun
from tests.e2e.replay.run.variant import EngineVariant


@pytest.mark.skipif(
    os.environ.get("HSCAFFOLD_REPLAY_FULL") != "1",
    reason="The replay run is paid: the maintainer sets HSCAFFOLD_REPLAY_FULL=1.",
)
@pytest.mark.skipif(
    any(shutil.which(program) is None for program in ("claude", "uv", "git")),
    reason="claude, uv and git are needed.",
)
@pytest.mark.timeout(0)
class TestPaidReplay:
    ROOT: ClassVar[Path] = Path(__file__).resolve().parents[3]
    AUTHOR: ClassVar[str] = "Replay"
    EMAIL: ClassVar[str] = "replay@example.com"

    def _environment(self, wrapper: Path) -> Dict[str, str]:
        environment = dict(os.environ)
        environment.update(
            {
                "PATH": f"{wrapper}{os.pathsep}{environment.get('PATH', '')}",
                "NO_COLOR": "1",
                "GIT_AUTHOR_NAME": self.AUTHOR,
                "GIT_AUTHOR_EMAIL": self.EMAIL,
                "GIT_COMMITTER_NAME": self.AUTHOR,
                "GIT_COMMITTER_EMAIL": self.EMAIL,
            }
        )
        return environment

    def test_the_maintainer_s_run_compares_the_changed_engine_and_keeps_the_baseline(
        self, tmp_path_factory: pytest.TempPathFactory
    ) -> None:
        catalog = ReplayCatalog()
        change = os.environ["HSCAFFOLD_REPLAY_CHANGE"]
        kind = os.environ["HSCAFFOLD_REPLAY_KIND"]
        release = os.environ["HSCAFFOLD_REPLAY_RELEASE"]
        changed_engine = Path(os.environ["HSCAFFOLD_REPLAY_CHANGED"]).absolute()
        count = int(os.environ.get("HSCAFFOLD_REPLAY_RUNS", str(catalog.runs())))
        assert kind in catalog.changes()
        claude = Path(str(shutil.which("claude")))
        install = EngineInstall(self.ROOT, tmp_path_factory.mktemp("install"))
        current_engine = install.install(install.build())
        suite = ReferenceSuite(catalog.tickets())
        suite.check()
        comparison = ReplayComparison(catalog.better(), catalog.model_measures(), catalog.flag_measures())
        spreads: Dict[str, List[MeasureSpread]] = {}
        costs: List[float] = []
        for variant in (EngineVariant("current", current_engine, {}), EngineVariant("changed", changed_engine, {})):
            runs: List[List[ContenderMeasures]] = []
            for _ in range(count):
                work = tmp_path_factory.mktemp("work")
                log = work / "usage.jsonl"
                wrapper = tmp_path_factory.mktemp("wrapper")
                AgentWrapper().write(wrapper, claude, log)
                usage = UsageLog(log)
                replay = ReplayRun(suite.tickets(), work, self._environment(wrapper), usage)
                runs.append(replay.run(variant))
                costs.append(usage.since(0)[2])
            assert all([measures.sample for measures in run] == catalog.tickets() for run in runs)
            spreads[variant.name] = comparison.spreads(runs)
        cost_usd = sum(costs)
        deltas = comparison.compare(spreads["current"], spreads["changed"])
        page = ReplayPage()
        text = page.render(change, kind, deltas, comparison.flagged(deltas), "full", cost_usd)
        page.write(text, self.ROOT / "docs" / "head-to-head" / "replay.md")
        ReplayBaseline().write(BaselineRecord(release, "full", cost_usd, spreads["current"]))
        assert sorted({delta.ticket for delta in deltas}) == sorted(catalog.tickets())
        assert cost_usd > 0
