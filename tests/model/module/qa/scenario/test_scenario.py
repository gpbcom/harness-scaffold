from __future__ import annotations

# Standard library imports
from datetime import datetime, timedelta, timezone
from typing import Dict, Type, Union

# Third-party imports
import pytest
import yaml
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.qa.enums import Severity, Surface
from hscaffold.model.module.qa.scenario.ambiguity.ambiguity import ScenarioAmbiguity
from hscaffold.model.module.qa.scenario.enums import ScenarioKind, ScenarioOracle, ScenarioStatus
from hscaffold.model.module.qa.scenario.exception import (
    SEInvalidQaScenarioException,
    SEQaScenarioInvalidAmbiguity,
    SEQaScenarioInvalidClock,
    SEQaScenarioInvalidFixtures,
    SEQaScenarioInvalidGiven,
    SEQaScenarioInvalidId,
    SEQaScenarioInvalidKind,
    SEQaScenarioInvalidOracle,
    SEQaScenarioInvalidPersona,
    SEQaScenarioInvalidRelease,
    SEQaScenarioInvalidRuleRefs,
    SEQaScenarioInvalidScript,
    SEQaScenarioInvalidSeverityIfFailed,
    SEQaScenarioInvalidSpecRefs,
    SEQaScenarioInvalidStatus,
    SEQaScenarioInvalidSurface,
    SEQaScenarioInvalidThen,
    SEQaScenarioInvalidTitle,
    SEQaScenarioInvalidWhen,
    SEQaScenarioNoScript,
)
from hscaffold.model.module.qa.scenario.scenario import QaScenario

REQUIRED = [
    "id",
    "title",
    "kind",
    "persona",
    "release",
    "spec-refs",
    "rule-refs",
    "fixtures",
    "surface",
    "given",
    "when",
    "then",
    "oracle",
    "severity-if-failed",
    "status",
]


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
        "clock": "2027-03-02T09:30:00+01:00",
        "surface": "gui",
        "given": ["The technician is signed in"],
        "when": ["The technician adds a line to a closed order"],
        "then": ["The order is refused (UC-A1-04)"],
        "oracle": "state",
        "severity-if-failed": "S1",
        "ambiguity": None,
        "script": "qa/scripts/1.4/test_sc_0042.py",
        "status": "candidate",
    }


def a_scenario(**changes: JsonValue) -> QaScenario:
    data = a_scenario_data()
    data.update(changes)
    return QaScenario.model_validate(data)


class TestQaScenario:
    def test_defaults(self) -> None:
        data = {key: value for key, value in a_scenario_data().items() if key in REQUIRED}
        scenario = QaScenario.model_validate(data)
        assert scenario.clock is None
        assert scenario.ambiguity is None
        assert scenario.script is None

    @pytest.mark.parametrize("key", REQUIRED)
    def test_a_missing_required_key_is_located_at_its_kebab_case_key(self, key: str) -> None:
        data = a_scenario_data()
        del data[key]
        with pytest.raises(ValidationError) as caught:
            QaScenario.model_validate(data)
        assert caught.value.errors()[0]["loc"] == (key,)

    def test_full_valid_construction(self) -> None:
        scenario = a_scenario()
        assert scenario.id == "SC-1.4-TECH-0042"
        assert scenario.title == "A closed order refuses new lines"
        assert scenario.kind is ScenarioKind.RULE
        assert scenario.persona == "field-technician"
        assert scenario.release == "1.4"
        assert scenario.spec_refs == ["UC-A1-04"]
        assert scenario.rule_refs == ["R-A1-07"]
        assert scenario.fixtures == ["company-small"]
        assert scenario.clock == datetime(2027, 3, 2, 9, 30, tzinfo=timezone(timedelta(hours=1)))
        assert scenario.surface is Surface.GUI
        assert scenario.given == ["The technician is signed in"]
        assert scenario.when == ["The technician adds a line to a closed order"]
        assert scenario.then == ["The order is refused (UC-A1-04)"]
        assert scenario.oracle is ScenarioOracle.STATE
        assert scenario.severity_if_failed is Severity.S1
        assert scenario.ambiguity is None
        assert scenario.script == "qa/scripts/1.4/test_sc_0042.py"
        assert scenario.status is ScenarioStatus.CANDIDATE

    def test_keys_are_also_read_by_field_name(self) -> None:
        data = a_scenario_data()
        data["spec_refs"] = data.pop("spec-refs")
        data["severity_if_failed"] = data.pop("severity-if-failed")
        assert QaScenario.model_validate(data) == a_scenario()

    @pytest.mark.parametrize("field", ["clock", "ambiguity", "script"])
    def test_none_becomes_the_default(self, field: str) -> None:
        assert getattr(a_scenario(**{field: None}), field) is None

    @pytest.mark.parametrize(
        ("field", "exception"),
        [
            ("id", SEQaScenarioInvalidId),
            ("title", SEQaScenarioInvalidTitle),
            ("kind", SEQaScenarioInvalidKind),
            ("persona", SEQaScenarioInvalidPersona),
            ("release", SEQaScenarioInvalidRelease),
            ("spec-refs", SEQaScenarioInvalidSpecRefs),
            ("rule-refs", SEQaScenarioInvalidRuleRefs),
            ("fixtures", SEQaScenarioInvalidFixtures),
            ("surface", SEQaScenarioInvalidSurface),
            ("given", SEQaScenarioInvalidGiven),
            ("when", SEQaScenarioInvalidWhen),
            ("then", SEQaScenarioInvalidThen),
            ("oracle", SEQaScenarioInvalidOracle),
            ("severity-if-failed", SEQaScenarioInvalidSeverityIfFailed),
            ("status", SEQaScenarioInvalidStatus),
        ],
    )
    def test_none_for_a_required_field_is_refused(self, field: str, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_scenario(**{field: None})

    @pytest.mark.parametrize(
        ("field", "bad", "exception"),
        [
            ("id", "", SEQaScenarioInvalidId),
            ("id", "SC 1", SEQaScenarioInvalidId),
            ("id", 3, SEQaScenarioInvalidId),
            ("title", "", SEQaScenarioInvalidTitle),
            ("title", "   ", SEQaScenarioInvalidTitle),
            ("title", 3, SEQaScenarioInvalidTitle),
            ("kind", "manual", SEQaScenarioInvalidKind),
            ("kind", "", SEQaScenarioInvalidKind),
            ("kind", 3, SEQaScenarioInvalidKind),
            ("persona", "Field Technician", SEQaScenarioInvalidPersona),
            ("persona", "Field-Technician", SEQaScenarioInvalidPersona),
            ("persona", "", SEQaScenarioInvalidPersona),
            ("persona", 3, SEQaScenarioInvalidPersona),
            ("release", "", SEQaScenarioInvalidRelease),
            ("release", "1 4", SEQaScenarioInvalidRelease),
            ("release", 1.4, SEQaScenarioInvalidRelease),
            ("spec-refs", [], SEQaScenarioInvalidSpecRefs),
            ("spec-refs", "UC-A1-04", SEQaScenarioInvalidSpecRefs),
            ("spec-refs", ["not an id"], SEQaScenarioInvalidSpecRefs),
            ("rule-refs", [], SEQaScenarioInvalidRuleRefs),
            ("rule-refs", [""], SEQaScenarioInvalidRuleRefs),
            ("rule-refs", "R-A1-07", SEQaScenarioInvalidRuleRefs),
            ("fixtures", [], SEQaScenarioInvalidFixtures),
            ("fixtures", [""], SEQaScenarioInvalidFixtures),
            ("fixtures", "company-small", SEQaScenarioInvalidFixtures),
            ("clock", "not a date", SEQaScenarioInvalidClock),
            ("clock", "2027-03-02T09:30:00", SEQaScenarioInvalidClock),
            ("clock", datetime(2027, 3, 2, 9, 30), SEQaScenarioInvalidClock),
            ("clock", 3, SEQaScenarioInvalidClock),
            ("surface", "phone", SEQaScenarioInvalidSurface),
            ("surface", 3, SEQaScenarioInvalidSurface),
            ("given", [], SEQaScenarioInvalidGiven),
            ("given", [""], SEQaScenarioInvalidGiven),
            ("given", "A sentence", SEQaScenarioInvalidGiven),
            ("when", [], SEQaScenarioInvalidWhen),
            ("when", [3], SEQaScenarioInvalidWhen),
            ("when", "A sentence", SEQaScenarioInvalidWhen),
            ("then", [], SEQaScenarioInvalidThen),
            ("then", [3], SEQaScenarioInvalidThen),
            ("then", "Refused (UC-A1-04)", SEQaScenarioInvalidThen),
            ("oracle", "guess", SEQaScenarioInvalidOracle),
            ("oracle", 3, SEQaScenarioInvalidOracle),
            ("severity-if-failed", "S5", SEQaScenarioInvalidSeverityIfFailed),
            ("severity-if-failed", "s1", SEQaScenarioInvalidSeverityIfFailed),
            ("severity-if-failed", 1, SEQaScenarioInvalidSeverityIfFailed),
            ("ambiguity", "unclear", SEQaScenarioInvalidAmbiguity),
            ("ambiguity", 3, SEQaScenarioInvalidAmbiguity),
            ("script", "", SEQaScenarioInvalidScript),
            ("script", "/abs/test.py", SEQaScenarioInvalidScript),
            ("script", "../test.py", SEQaScenarioInvalidScript),
            ("script", "a\\b.py", SEQaScenarioInvalidScript),
            ("script", 3, SEQaScenarioInvalidScript),
            ("status", "done", SEQaScenarioInvalidStatus),
            ("status", 3, SEQaScenarioInvalidStatus),
        ],
    )
    def test_rejects_bad_values(self, field: str, bad: JsonValue, exception: Type[SEInvalidModelException]) -> None:
        with pytest.raises(exception):
            a_scenario(**{field: bad})

    @pytest.mark.parametrize(
        ("field", "key"),
        [("spec-refs", "spec-refs"), ("rule-refs", "rule-refs"), ("severity-if-failed", "severity-if-failed")],
    )
    def test_the_message_of_an_exception_names_the_kebab_case_key(self, field: str, key: str) -> None:
        with pytest.raises(SEInvalidQaScenarioException, match=key):
            a_scenario(**{field: None})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            a_scenario(colour="red")

    def test_the_model_is_frozen(self) -> None:
        with pytest.raises(ValidationError):
            a_scenario().title = "Another"

    def test_an_accepted_scenario_without_a_script_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioNoScript):
            a_scenario(status="accepted", script=None)

    def test_an_accepted_scenario_with_a_script_is_accepted(self) -> None:
        assert a_scenario(status="accepted").status is ScenarioStatus.ACCEPTED

    @pytest.mark.parametrize("status", ["draft", "candidate", "retired"])
    def test_a_scenario_that_is_not_accepted_needs_no_script(self, status: str) -> None:
        assert a_scenario(status=status, script=None).script is None

    def test_a_clock_without_an_offset_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioInvalidClock):
            a_scenario(clock="2027-03-02T09:30:00")

    def test_a_clock_given_as_an_aware_datetime_loads(self) -> None:
        moment = datetime(2027, 3, 2, 9, 30, tzinfo=timezone(timedelta(hours=1)))
        data: Dict[str, Union[JsonValue, datetime]] = {**a_scenario_data(), "clock": moment}
        assert QaScenario.model_validate(data).clock == moment

    def test_a_clock_read_by_yaml_loads(self) -> None:
        data = yaml.safe_load(
            "id: SC-1\ntitle: T\nkind: rule\npersona: p\nrelease: '1.4'\nspec-refs: [UC-A1-04]\n"
            "rule-refs: [R-1]\nfixtures: [f]\nclock: 2027-03-02T09:30:00+01:00\nsurface: gui\n"
            "given: [G]\nwhen: [W]\nthen: ['T (UC-A1-04)']\noracle: state\nseverity-if-failed: S1\n"
            "status: draft\n"
        )
        scenario = QaScenario.model_validate(data)
        assert scenario.clock is not None
        assert scenario.clock.utcoffset() == timedelta(hours=1)

    def test_release_one_point_four_given_as_a_float_is_refused(self) -> None:
        with pytest.raises(SEQaScenarioInvalidRelease):
            a_scenario(release=1.4)

    def test_an_ambiguity_given_as_a_mapping_is_built(self) -> None:
        scenario = a_scenario(
            ambiguity={"question": "Which?", "spec-refs": ["UC-A1-04"], "options": ["One", "Two"]},
        )
        assert isinstance(scenario.ambiguity, ScenarioAmbiguity)
        assert scenario.ambiguity.options == ["One", "Two"]

    def test_an_ambiguity_given_as_a_model_is_kept(self) -> None:
        ambiguity = ScenarioAmbiguity(question="Which?", spec_refs=["UC-A1-04"], options=["One"])
        data: Dict[str, Union[JsonValue, ScenarioAmbiguity]] = {**a_scenario_data(), "ambiguity": ambiguity}
        assert QaScenario.model_validate(data).ambiguity == ambiguity

    @pytest.mark.parametrize("kind", ["rule", "journey", "ux", "upgrade"])
    def test_a_kind_is_accepted_as_its_value(self, kind: str) -> None:
        assert a_scenario(kind=kind).kind is ScenarioKind(kind)

    @pytest.mark.parametrize(
        "exception",
        [
            SEQaScenarioInvalidAmbiguity,
            SEQaScenarioInvalidClock,
            SEQaScenarioInvalidScript,
            SEQaScenarioInvalidThen,
            SEQaScenarioNoScript,
        ],
    )
    def test_each_exception_derives_from_the_model_base(self, exception: type) -> None:
        assert issubclass(exception, SEInvalidQaScenarioException)
        assert issubclass(SEInvalidQaScenarioException, SEInvalidModelException)

    def test_round_trip(self) -> None:
        scenario = a_scenario()
        dumped = scenario.model_dump(by_alias=True)
        assert "spec-refs" in dumped
        assert "severity-if-failed" in dumped
        assert QaScenario.model_validate(dumped) == scenario
        assert QaScenario.model_validate_json(scenario.model_dump_json(by_alias=True)) == scenario
