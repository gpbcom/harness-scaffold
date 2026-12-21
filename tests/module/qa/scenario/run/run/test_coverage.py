from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict

from hscaffold.module.qa.scenario.store.store import ScenarioStore
from tests.module.qa.scenario.run.run.helpers import (
    ADDED,
    ALL_IDS,
    CHANGED,
    CURRENT,
    LATER,
    UNCHANGED,
    build_run,
    default_answers,
    previous_ids,
    seed_previous,
    tree,
)
from tests.module.qa.scenario.run.stand_in_agent import StandInCompilerAgent


class TestCoverage:
    def test_the_agent_is_asked_exactly_for_the_delta(self, project: Dict[str, Path]) -> None:
        seed_previous(project["scenarios"])
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        asyncio.run(run.execute())

        assert run.delta is not None
        assert agent.called() == sorted(run.delta.to_compile) == [CHANGED, ADDED]

    def test_the_files_written_cite_only_delivered_items(self, project: Dict[str, Path]) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        asyncio.run(run.execute())

        written = ScenarioStore(project["scenarios"]).read(CURRENT)
        assert written
        for scenario in written:
            assert set(scenario.spec_refs) <= {UNCHANGED, CHANGED, ADDED}
            assert all(LATER not in line for line in scenario.then)

    def test_an_item_the_manifest_lists_as_later_gets_no_call_no_file_and_no_finding(
        self, project: Dict[str, Path]
    ) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        asyncio.run(run.execute())

        assert agent.count(LATER) == 0
        assert not [name for name in tree(project["scenarios"]) if LATER in name]
        assert run.compilation is not None
        assert LATER in run.compilation.not_yet_delivered
        assert all(finding.spec_id != LATER for finding in run.compilation.findings)

    def test_the_first_release_compiles_the_whole_manifest(self, project: Dict[str, Path]) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent, first_release=True)

        asyncio.run(run.execute())

        assert agent.called() == [UNCHANGED, CHANGED, ADDED]
        assert run.compilation is not None
        assert run.compilation.kept == []
        assert len(run.compilation.written) == 3

    def test_accepted_scenarios_of_unchanged_items_are_kept_and_not_rewritten(self, project: Dict[str, Path]) -> None:
        seed_previous(project["scenarios"])
        before = tree(project["scenarios"])
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        asyncio.run(run.execute())

        after = tree(project["scenarios"])
        assert run.compilation is not None
        assert run.compilation.kept == [previous_ids()[0]]
        assert {name: data for name, data in after.items() if name in before} == before
        assert [scenario.id for scenario in run.scenarios] == run.compilation.written
        assert not set(previous_ids()) & set(run.compilation.written)
