from __future__ import annotations

from copy import deepcopy
from pathlib import Path
from typing import List, Optional

import pytest

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.commit.commit import CommitScenarios
from hscaffold.module.qa.scenario.store.store import ScenarioStore


class TestCommitScenarios:
    @staticmethod
    def scenario(scenario_id: str, release: str, spec_refs: List[str], title: str = "A title") -> QaScenario:
        data = deepcopy(FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True))
        data.update({"id": scenario_id, "release": release, "spec-refs": spec_refs, "title": title})
        loaded = QaScenario.model_validate(data)
        return loaded

    def store(self, root: Path, *scenarios: QaScenario) -> ScenarioStore:
        store = ScenarioStore(root)
        for scenario in scenarios:
            store.write(scenario)
        return store

    def test_every_scenario_of_each_delivered_release_is_selected(self, tmp_path: Path) -> None:
        scenarios = [
            self.scenario("SC-1", "1.0", ["UC-A1-01"]),
            self.scenario("SC-2", "1.0", ["UC-A1-02"]),
            self.scenario("SC-3", "1.1", ["UC-A1-03"]),
        ]
        store = self.store(tmp_path, *scenarios, self.scenario("SC-4", "0.9", ["UC-A1-01"]))
        assert CommitScenarios(store).select(["1.0", "1.1"], None, ["UC-A1-01"]) == scenarios

    @pytest.mark.parametrize(
        ("spec_ids", "expected"),
        [
            (["UC-A1-01"], ["SC-1", "SC-2"]),
            (["UC-A1-02"], ["SC-2"]),
            (["UC-A1-01", "UC-A1-03"], ["SC-1", "SC-2", "SC-3"]),
            (["UC-Z9-99"], []),
        ],
    )
    def test_only_the_current_scenarios_that_cite_a_ticket_item_are_added(
        self, tmp_path: Path, spec_ids: List[str], expected: List[str]
    ) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-1", "2.0", ["UC-A1-01"]),
            self.scenario("SC-2", "2.0", ["UC-A1-01", "UC-A1-02"]),
            self.scenario("SC-3", "2.0", ["UC-A1-03"]),
        )
        selected = CommitScenarios(store).select([], "2.0", spec_ids)
        assert [item.id for item in selected] == expected

    def test_the_regression_scripts_and_the_ticket_scenarios_are_selected_together(self, tmp_path: Path) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-9", "1.0", ["UC-A1-09"]),
            self.scenario("SC-1", "2.0", ["UC-A1-01"]),
            self.scenario("SC-2", "2.0", ["UC-A1-02"]),
        )
        selected = CommitScenarios(store).select(["1.0"], "2.0", ["UC-A1-01"])
        assert [item.id for item in selected] == ["SC-1", "SC-9"]

    def test_a_scenario_of_two_releases_is_listed_once_and_the_first_one_met_is_kept(self, tmp_path: Path) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-1", "1.0", ["UC-A1-01"], "The first"),
            self.scenario("SC-1", "1.1", ["UC-A1-01"], "The second"),
            self.scenario("SC-1", "2.0", ["UC-A1-01"], "The third"),
        )
        selected = CommitScenarios(store).select(["1.0", "1.1"], "2.0", ["UC-A1-01"])
        assert [(item.id, item.title) for item in selected] == [("SC-1", "The first")]

    def test_the_list_is_sorted_by_id_across_releases(self, tmp_path: Path) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-4", "1.0", ["UC-A1-01"]),
            self.scenario("SC-2", "1.1", ["UC-A1-01"]),
            self.scenario("SC-3", "2.0", ["UC-A1-01"]),
            self.scenario("SC-1", "2.0", ["UC-A1-01"]),
        )
        selected = CommitScenarios(store).select(["1.0", "1.1"], "2.0", ["UC-A1-01"])
        assert [item.id for item in selected] == ["SC-1", "SC-2", "SC-3", "SC-4"]

    @pytest.mark.parametrize(("delivered", "current"), [(["1.0", "9.9"], None), (["1.0"], "9.9")])
    def test_a_release_with_no_folder_adds_nothing(
        self, tmp_path: Path, delivered: List[str], current: Optional[str]
    ) -> None:
        store = self.store(tmp_path, self.scenario("SC-1", "1.0", ["UC-A1-01"]))
        selected = CommitScenarios(store).select(delivered, current, ["UC-A1-01"])
        assert [item.id for item in selected] == ["SC-1"]

    def test_no_spec_id_gives_the_regression_scripts_only(self, tmp_path: Path) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-1", "1.0", ["UC-A1-01"]),
            self.scenario("SC-2", "2.0", ["UC-A1-01"]),
        )
        selected = CommitScenarios(store).select(["1.0"], "2.0", [])
        assert [item.id for item in selected] == ["SC-1"]

    def test_two_selections_give_equal_lists(self, tmp_path: Path) -> None:
        store = self.store(
            tmp_path,
            self.scenario("SC-2", "1.0", ["UC-A1-01"]),
            self.scenario("SC-1", "2.0", ["UC-A1-01"]),
        )
        selector = CommitScenarios(store)
        first = selector.select(["1.0"], "2.0", ["UC-A1-01"])
        assert selector.select(["1.0"], "2.0", ["UC-A1-01"]) == first

    @pytest.mark.parametrize(("delivered", "current"), [(["1.0"], None), ([], "1.0")])
    def test_a_scenario_file_refused_by_the_known_ids_is_not_hidden(
        self, tmp_path: Path, delivered: List[str], current: Optional[str]
    ) -> None:
        store = self.store(tmp_path, self.scenario("SC-1", "1.0", ["UC-A1-04"]))
        with pytest.raises(SEQaContractInvalid):
            CommitScenarios(store).select(delivered, current, ["UC-A1-04"], ["UC-OTHER-01"])
