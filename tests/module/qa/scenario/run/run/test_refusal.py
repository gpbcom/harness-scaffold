from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict

import pytest

from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.exception import SEScenarioCompileFailed, SEScenarioPersonaMissing
from hscaffold.module.qa.scenario.store.store import ScenarioStore
from tests.module.qa.scenario.run.run.helpers import (
    ADDED,
    ALL_IDS,
    CHANGED,
    CURRENT,
    build_run,
    default_answers,
    write_manifest,
)
from tests.module.qa.scenario.run.stand_in_agent import StandInCompilerAgent


class TestRefusal:
    def test_a_then_with_no_citation_is_asked_again_twice_and_the_item_fails_with_no_file(
        self, project: Dict[str, Path]
    ) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), {ADDED: 99})
        run = build_run(project, agent, failure_limit_pct=100)

        asyncio.run(run.execute())

        assert agent.count(ADDED) == 3
        assert run.compilation is not None
        assert run.compilation.failed == [ADDED]
        assert not [scenario for scenario in ScenarioStore(project["scenarios"]).read(CURRENT) if ADDED in scenario.id]

    def test_an_agent_run_that_fails_is_asked_again_and_the_item_is_compile_failed_beside_written_ones(
        self, project: Dict[str, Path]
    ) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), fail_first={ADDED: 99})
        run = build_run(project, agent, failure_limit_pct=100)

        asyncio.run(run.execute())

        assert agent.count(ADDED) == 3
        assert run.compilation is not None
        assert run.compilation.failed == [ADDED]
        assert [scenario.id for scenario in ScenarioStore(project["scenarios"]).read(CURRENT)] == [
            f"SC-{CURRENT}-{CHANGED}-01"
        ]

    def test_an_agent_run_that_fails_once_is_asked_again_and_written(self, project: Dict[str, Path]) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), fail_first={ADDED: 1})
        run = build_run(project, agent)

        asyncio.run(run.execute())

        assert agent.count(ADDED) == 2
        assert run.compilation is not None
        assert run.compilation.failed == []

    def test_one_good_retry_writes_the_scenario(self, project: Dict[str, Path]) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), {ADDED: 1})
        run = build_run(project, agent)

        asyncio.run(run.execute())

        assert agent.count(ADDED) == 2
        assert run.compilation is not None
        assert run.compilation.failed == []
        assert [scenario.id for scenario in run.scenarios if ADDED in scenario.id] == [f"SC-{CURRENT}-{ADDED}-01"]

    def test_more_failures_than_the_limit_raise_after_the_valid_files_are_written(
        self, project: Dict[str, Path]
    ) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), {ADDED: 99})
        run = build_run(project, agent)

        with pytest.raises(SEScenarioCompileFailed):
            asyncio.run(run.execute())

        assert run.compilation is not None
        assert run.compilation.failed == [ADDED]
        assert [scenario.id for scenario in ScenarioStore(project["scenarios"]).read(CURRENT)] == [
            f"SC-{CURRENT}-{CHANGED}-01"
        ]

    def test_a_limit_above_the_share_passes(self, project: Dict[str, Path]) -> None:
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS), {ADDED: 99})
        run = build_run(project, agent, failure_limit_pct=60)

        asyncio.run(run.execute())

        assert run.compilation is not None
        assert run.compilation.failed == [ADDED]

    def test_a_manifest_citing_an_unknown_id_is_refused_and_names_it(self, project: Dict[str, Path]) -> None:
        write_manifest(project["manifest"], CURRENT, [CHANGED, "UC-F9-99"])
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        with pytest.raises(SEQaContractInvalid) as raised:
            asyncio.run(run.execute())

        assert "UC-F9-99" in str(raised.value)
        assert agent.calls == []

    def test_a_missing_personas_folder_is_refused(self, project: Dict[str, Path], tmp_path: Path) -> None:
        project["personas"] = tmp_path / "no-personas"
        agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
        run = build_run(project, agent)

        with pytest.raises(SEScenarioPersonaMissing):
            asyncio.run(run.execute())

        assert agent.calls == []
