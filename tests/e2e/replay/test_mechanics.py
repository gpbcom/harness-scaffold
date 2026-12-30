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
from tests.e2e.benchmark.measure.measure import ContenderMeasures
from tests.e2e.benchmark.spread.spread import MeasureSpread
from tests.e2e.replay.baseline.baseline import ReplayBaseline
from tests.e2e.replay.baseline.record import BaselineRecord
from tests.e2e.replay.catalog.catalog import ReplayCatalog
from tests.e2e.replay.comparison.comparison import ReplayComparison
from tests.e2e.replay.comparison.delta import MeasureDelta
from tests.e2e.replay.reference.suite import ReferenceSuite
from tests.e2e.replay.result.decision import ReleaseDecision
from tests.e2e.replay.result.page import ReplayPage
from tests.e2e.replay.run.run import ReplayRun
from tests.e2e.replay.run.stand_in_engine import StandInEngine
from tests.e2e.replay.run.variant import EngineVariant
from tests.e2e.replay.trial.addition import AdditionTrial
from tests.e2e.replay.trial.tier import TierTrial


@pytest.mark.skipif(sys.platform == "win32", reason="The stand-in agent, engine and wrapper are shebang scripts.")
@pytest.mark.skipif(
    shutil.which("git") is None or shutil.which("python3") is None, reason="git and python3 are needed."
)
@pytest.mark.timeout(1200)
class TestReplayMechanics:
    AUTHOR: ClassVar[str] = "Replay"
    EMAIL: ClassVar[str] = "replay@example.com"
    CHANGE: ClassVar[str] = "A stricter review brief"
    KIND: ClassVar[str] = "workflow-pack"
    RELEASE: ClassVar[str] = "1.0.0"
    FINDINGS: ClassVar[str] = "review-findings"
    MODE: ClassVar[str] = "stand-in"

    @classmethod
    def _environment(cls, wrapper: Path, home: Path) -> Dict[str, str]:
        environment = dict(os.environ)
        environment.update(
            {
                "PATH": f"{wrapper}{os.pathsep}{environment.get('PATH', '')}",
                "HOME": str(home),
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
        catalog = ReplayCatalog()
        suite = ReferenceSuite(catalog.tickets())
        suite.check()
        stand_in = StandInAgent().write(tmp_path_factory.mktemp("stand-in"))
        home = tmp_path_factory.mktemp("home")
        engines = {
            name: StandInEngine().write(tmp_path_factory.mktemp(f"engine-{name}"), rounds=1, findings=findings)
            for name, findings in (("current", 1), ("changed", 4), ("lens", 3))
        }
        comparison = ReplayComparison(catalog.better(), catalog.model_measures(), catalog.flag_measures())
        spreads: Dict[str, List[MeasureSpread]] = {}
        costs: List[float] = []
        for label, name in (("current", "current"), ("again", "current"), ("changed", "changed"), ("lens", "lens")):
            variant = EngineVariant(name, engines[name], {})
            runs: List[List[ContenderMeasures]] = []
            for _ in range(catalog.runs()):
                work = tmp_path_factory.mktemp("work")
                log = work / "usage.jsonl"
                wrapper = tmp_path_factory.mktemp("wrapper")
                AgentWrapper().write(wrapper, stand_in, log)
                usage = UsageLog(log)
                replay = ReplayRun(suite.tickets(), work, cls._environment(wrapper, home), usage)
                runs.append(replay.run(variant))
                costs.append(usage.since(0)[2])
            spreads[label] = comparison.spreads(runs)
        return SimpleNamespace(catalog=catalog, comparison=comparison, spreads=spreads, cost_usd=sum(costs))

    def _deltas(self, outcome: SimpleNamespace, current: str, changed: str) -> List[MeasureDelta]:
        comparison: ReplayComparison = outcome.comparison
        return comparison.compare(outcome.spreads[current], outcome.spreads[changed])

    def _addition(self, outcome: SimpleNamespace) -> AdditionTrial:
        return AdditionTrial(outcome.comparison, outcome.catalog.finding_cost_max_usd())

    def test_each_ticket_has_every_catalogue_measure_on_both_sides(self, outcome: SimpleNamespace) -> None:
        catalog: ReplayCatalog = outcome.catalog
        expected: List[Tuple[str, str]] = sorted(product(catalog.tickets(), catalog.measures()))

        deltas = self._deltas(outcome, "current", "changed")

        assert sorted((delta.ticket, delta.measure) for delta in deltas) == expected
        for side in ("current", "changed"):
            rows = sorted((spread.sample, spread.measure) for spread in outcome.spreads[side])
            assert rows == expected
            assert all(spread.runs == catalog.runs() for spread in outcome.spreads[side])

    def test_a_pack_change_with_more_review_findings_is_flagged(self, outcome: SimpleNamespace) -> None:
        deltas = self._deltas(outcome, "current", "changed")

        findings = [delta for delta in deltas if delta.measure == self.FINDINGS]

        assert findings
        assert all(delta.worse for delta in findings), findings
        assert outcome.comparison.flagged(deltas)

    def test_the_page_of_a_flagged_change_holds_the_flag_line(self, outcome: SimpleNamespace) -> None:
        deltas = self._deltas(outcome, "current", "changed")
        flagged = outcome.comparison.flagged(deltas)

        text = ReplayPage().render(self.CHANGE, self.KIND, deltas, flagged, self.MODE, outcome.cost_usd)

        assert ReplayPage.FLAG_LINE in text

    def test_a_flagged_change_ships_only_with_the_decision_in_the_release_notes(self, outcome: SimpleNamespace) -> None:
        flagged = outcome.comparison.flagged(self._deltas(outcome, "current", "changed"))
        decision = ReleaseDecision()
        notes = "# Release notes\n"

        decided = f"{notes}\n{decision.line(self.CHANGE, 'ship it')}\n"

        assert not decision.ships(self.CHANGE, flagged, notes)
        assert decision.ships(self.CHANGE, flagged, decided)

    def test_an_equal_second_run_of_the_current_engine_is_not_flagged(self, outcome: SimpleNamespace) -> None:
        deltas = self._deltas(outcome, "current", "again")

        assert not outcome.comparison.flagged(deltas)

    def test_the_stand_in_baseline_written_reads_back_the_same_spreads(
        self, outcome: SimpleNamespace, tmp_path: Path
    ) -> None:
        baseline = ReplayBaseline(tmp_path / "baseline.json")
        record = BaselineRecord(self.RELEASE, self.MODE, outcome.cost_usd, outcome.spreads["current"])

        baseline.write(record)

        read = baseline.read()
        assert read.mode == self.MODE
        assert sorted(read.spreads) == sorted(outcome.spreads["current"])

    def test_a_lens_that_finds_more_at_the_same_cost_enters(self, outcome: SimpleNamespace) -> None:
        assert self._addition(outcome).enters(outcome.spreads["current"], outcome.spreads["lens"])

    def test_an_addition_that_finds_nothing_more_is_refused(self, outcome: SimpleNamespace) -> None:
        assert not self._addition(outcome).enters(outcome.spreads["current"], outcome.spreads["current"])

    def test_a_trial_equal_to_the_baseline_is_kept(self, outcome: SimpleNamespace) -> None:
        trial = TierTrial(outcome.comparison, outcome.catalog.baseline_tier())

        assert trial.kept(outcome.spreads["current"], outcome.spreads["current"])

    def test_a_baseline_with_one_role_on_a_smaller_tier_is_refused(self, outcome: SimpleNamespace) -> None:
        baseline_tier = outcome.catalog.baseline_tier()
        trial = TierTrial(outcome.comparison, baseline_tier)

        with pytest.raises(ValueError, match="reviewer"):
            trial.check_baseline({"planner": baseline_tier, "reviewer": "mid"})
