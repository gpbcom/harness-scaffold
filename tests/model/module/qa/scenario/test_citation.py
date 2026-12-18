from __future__ import annotations

# Standard library imports
from typing import Dict, List, Optional

# Third-party imports
import pytest
from pydantic import JsonValue

# First-party imports
from hscaffold.model.module.qa.scenario.exception import (
    SEQaScenarioInvalidThen,
    SEQaScenarioJudgeOutsideUx,
    SEQaScenarioNoCitation,
    SEQaScenarioUnknownSpecRef,
)
from hscaffold.model.module.qa.scenario.scenario import QaScenario


def a_scenario_data() -> Dict[str, JsonValue]:
    return {
        "id": "SC-1.4-TECH-0042",
        "title": "A closed order refuses new lines",
        "kind": "rule",
        "persona": "field-technician",
        "release": "1.4",
        "spec-refs": ["UC-A1-04"],
        "rule-refs": ["R-A1-07"],
        "fixtures": ["company-small"],
        "surface": "gui",
        "given": ["The technician is signed in"],
        "when": ["The technician adds a line to a closed order"],
        "then": ["The order is refused (UC-A1-04)"],
        "oracle": "state",
        "severity-if-failed": "S1",
        "status": "draft",
    }


def a_scenario(context: Optional[Dict[str, List[str]]] = None, **changes: JsonValue) -> QaScenario:
    data = a_scenario_data()
    data.update(changes)
    return QaScenario.model_validate(data, context=context)


def a_spec_refs(identifiers: List[str]) -> Dict[str, JsonValue]:
    refs: List[JsonValue] = list(identifiers)
    return {"spec-refs": refs}


class TestScenarioCitation:
    def test_a_then_line_with_no_citation_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioNoCitation):
            a_scenario(then=["The order is refused"])

    def test_one_line_without_a_citation_among_cited_ones_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioNoCitation):
            a_scenario(then=["The order is refused (UC-A1-04)", "The total is kept"])

    def test_a_line_whose_citation_is_not_at_its_end_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioNoCitation):
            a_scenario(then=["The order (UC-A1-04) is refused"])

    @pytest.mark.parametrize("line", ["The order is refused ()", "The order is refused (not an id)"])
    def test_a_citation_that_holds_no_identifier_is_refused(self, line: str) -> None:
        with pytest.raises(SEQaScenarioNoCitation):
            a_scenario(then=[line])

    def test_a_line_may_cite_several_identifiers_separated_by_commas(self) -> None:
        scenario = a_scenario(then=["The order is refused (UC-A1-04,BR-F8-03)"])
        assert scenario.then == ["The order is refused (UC-A1-04,BR-F8-03)"]

    def test_a_final_full_stop_after_the_citation_is_accepted(self) -> None:
        scenario = a_scenario(then=["The order is refused (UC-A1-04)."])
        assert scenario.then == ["The order is refused (UC-A1-04)."]

    def test_a_then_line_that_is_no_text_is_refused_as_a_then(self) -> None:
        with pytest.raises(SEQaScenarioInvalidThen):
            a_scenario(then=[3])

    @pytest.mark.parametrize("kind", ["rule", "journey", "upgrade"])
    def test_a_judge_oracle_is_refused_outside_ux(self, kind: str) -> None:
        with pytest.raises(SEQaScenarioJudgeOutsideUx):
            a_scenario(kind=kind, oracle="judge")

    def test_a_judge_oracle_is_accepted_for_ux(self) -> None:
        assert a_scenario(kind="ux", oracle="judge").oracle.value == "judge"

    @pytest.mark.parametrize("oracle", ["exact", "invariant", "state", "permission", "document"])
    def test_any_other_oracle_is_accepted_for_ux(self, oracle: str) -> None:
        assert a_scenario(kind="ux", oracle=oracle).oracle.value == oracle

    def test_known_identifiers_accept_every_cited_identifier(self) -> None:
        context = {"known-ids": ["UC-A1-04", "BR-F8-03"]}
        scenario = a_scenario(context, then=["The order is refused (UC-A1-04,BR-F8-03)"])
        assert scenario.spec_refs == ["UC-A1-04"]

    def test_a_spec_ref_absent_from_the_known_identifiers_is_refused_and_named(self) -> None:
        with pytest.raises(SEQaScenarioUnknownSpecRef, match="UC-Z9-99"):
            a_scenario({"known-ids": ["UC-A1-04"]}, **a_spec_refs(["UC-A1-04", "UC-Z9-99"]))

    def test_a_cited_identifier_absent_from_the_known_identifiers_is_refused_and_named(self) -> None:
        with pytest.raises(SEQaScenarioUnknownSpecRef, match="BR-F8-03"):
            a_scenario({"known-ids": ["UC-A1-04"]}, then=["The order is refused (UC-A1-04,BR-F8-03)"])

    def test_without_a_context_no_identifier_is_unknown(self) -> None:
        scenario = a_scenario(None, **a_spec_refs(["UC-Z9-99"]), then=["Refused (UC-Z9-98)"])
        assert scenario.spec_refs == ["UC-Z9-99"]
