from __future__ import annotations

from copy import deepcopy
from typing import Dict, List, Optional

import pytest
from pydantic import JsonValue

from hscaffold.model.module.qa.enums import ContractName
from hscaffold.model.module.qa.scenario.scenario import QaScenario
from hscaffold.module.qa.contract.contract import FleetContract
from hscaffold.module.qa.exception import SEQaContractInvalid
from hscaffold.module.qa.scenario.check.check import ScenarioCheck
from hscaffold.module.qa.scenario.exception import SEScenarioRefused


class TestScenarioCheck:
    KNOWN: List[str] = ["UC-A1-04", "R-A1-07", "UC-A1-09"]
    PERSONAS: List[str] = ["field-technician", "accountant"]

    @staticmethod
    def data(changes: Optional[Dict[str, JsonValue]] = None) -> Dict[str, JsonValue]:
        data = deepcopy(FleetContract(ContractName.SCENARIO).example().model_dump(mode="json", exclude_unset=True))
        data.update(changes or {})
        return data

    def run(self, data: Dict[str, JsonValue], spec_id: str = "UC-A1-04") -> QaScenario:
        return ScenarioCheck().check(data, "answer.yaml", spec_id, self.KNOWN, self.PERSONAS)

    def test_a_valid_mapping_returns_a_scenario(self) -> None:
        scenario = self.run(self.data())
        assert isinstance(scenario, QaScenario)
        assert scenario.id == "SC-1.4-TECH-0042"

    def test_a_then_line_that_cites_no_specification_is_refused(self) -> None:
        with pytest.raises(SEQaContractInvalid):
            self.run(self.data({"then": ["The new line is refused"]}))

    def test_a_citation_outside_the_known_ids_is_refused(self) -> None:
        with pytest.raises(SEQaContractInvalid):
            self.run(self.data({"then": ["The new line is refused (UC-NOPE-01)"]}))

    def test_a_spec_ref_outside_the_known_ids_is_refused(self) -> None:
        with pytest.raises(SEQaContractInvalid):
            self.run(self.data({"spec-refs": ["UC-A1-04", "UC-NOPE-01"]}))

    def test_a_judge_oracle_outside_a_ux_scenario_is_refused(self) -> None:
        with pytest.raises(SEQaContractInvalid):
            self.run(self.data({"oracle": "judge"}))

    def test_a_scenario_without_a_clock_is_refused(self) -> None:
        data = self.data()
        del data["clock"]
        with pytest.raises(SEScenarioRefused):
            self.run(data)

    def test_a_persona_outside_the_personas_is_refused(self) -> None:
        with pytest.raises(SEScenarioRefused):
            self.run(self.data({"persona": "stranger"}))

    def test_a_spec_id_outside_the_spec_refs_is_refused(self) -> None:
        with pytest.raises(SEScenarioRefused):
            self.run(self.data(), spec_id="UC-A1-09")
