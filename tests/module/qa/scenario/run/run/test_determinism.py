from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Dict

from tests.module.qa.scenario.run.run.helpers import (
    ADDED,
    ALL_IDS,
    CHANGED,
    answer_for,
    build_run,
    default_answers,
    seed_previous,
    tree,
)
from tests.module.qa.scenario.run.stand_in_agent import StandInCompilerAgent


class TestDeterminism:
    def test_two_runs_on_the_same_inputs_give_byte_identical_files_and_ids(
        self, project: Dict[str, Path], tmp_path: Path
    ) -> None:
        first, second = tmp_path / "first", tmp_path / "second"
        runs = []
        for folder in (first, second):
            seed_previous(folder)
            agent = StandInCompilerAgent(project["specs"], default_answers(ALL_IDS))
            run = build_run(project, agent, scenarios=folder)
            asyncio.run(run.execute())
            runs.append(run)

        assert tree(first) == tree(second)
        assert tree(first)
        assert [scenario.id for scenario in runs[0].scenarios] == [scenario.id for scenario in runs[1].scenarios]

    def test_answers_given_in_another_rule_order_give_the_same_files(
        self, project: Dict[str, Path], tmp_path: Path
    ) -> None:
        names = ["R-ONE", "R-TWO", "R-THREE"]
        folders = []
        for index, rules in enumerate([names, list(reversed(names))]):
            answers = {
                CHANGED: answer_for(CHANGED, rules, forbids=["R-TWO"]),
                ADDED: answer_for(ADDED, rules, forbids=["R-TWO"]),
            }
            folder = tmp_path / f"order-{index}"
            run = build_run(project, StandInCompilerAgent(project["specs"], answers), scenarios=folder)
            asyncio.run(run.execute())
            folders.append(folder)

        assert tree(folders[0]) == tree(folders[1])
        assert len(tree(folders[0])) == 8
