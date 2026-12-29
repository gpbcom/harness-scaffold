from __future__ import annotations

# Standard library imports
from typing import Dict, Type

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.module.ticket.schedule.pilot.exception import (
    SEInvalidPilotException,
    SEPilotInvalidAreas,
    SEPilotInvalidKind,
    SEPilotInvalidLabel,
    SEPilotInvalidOthers,
    SEPilotInvalidPilot,
)
from hscaffold.model.module.ticket.schedule.pilot.pilot import Pilot


def valid_data() -> Dict[str, JsonValue]:
    return {
        "kind": "python-package",
        "label": "Python package",
        "pilot": "T2.01",
        "areas": ["src/hscaffold/extension/"],
        "others": ["T2.02"],
    }


class TestPilot:
    def test_defaults(self) -> None:
        data = valid_data()
        del data["others"]

        assert Pilot.model_validate(data).others == []
        for name in ("kind", "label", "pilot", "areas"):
            assert Pilot.model_fields[name].is_required(), name

    def test_full_valid_construction(self) -> None:
        pilot = Pilot(
            kind=" python-package ",
            label=" Python package ",
            pilot="T2.01",
            areas=[" src/a/ ", "src/b/"],
            others=["T2.02", "T2.03"],
        )

        assert pilot.kind == "python-package"
        assert pilot.label == "Python package"
        assert pilot.pilot == "T2.01"
        assert pilot.areas == ["src/a/", "src/b/"]
        assert pilot.others == ["T2.02", "T2.03"]

    def test_none_becomes_the_default(self) -> None:
        assert Pilot.model_validate({**valid_data(), "others": None}).others == []

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("kind", "", SEPilotInvalidKind),
            ("kind", "Python", SEPilotInvalidKind),
            ("kind", "python_package", SEPilotInvalidKind),
            ("kind", "-python", SEPilotInvalidKind),
            ("kind", "1-python", SEPilotInvalidKind),
            ("kind", 5, SEPilotInvalidKind),
            ("kind", None, SEPilotInvalidKind),
            ("label", "", SEPilotInvalidLabel),
            ("label", "  ", SEPilotInvalidLabel),
            ("label", 5, SEPilotInvalidLabel),
            ("label", None, SEPilotInvalidLabel),
            ("pilot", "", SEPilotInvalidPilot),
            ("pilot", "T2.1", SEPilotInvalidPilot),
            ("pilot", "K01", SEPilotInvalidPilot),
            ("pilot", 5, SEPilotInvalidPilot),
            ("pilot", None, SEPilotInvalidPilot),
            ("areas", [], SEPilotInvalidAreas),
            ("areas", "src/", SEPilotInvalidAreas),
            ("areas", [""], SEPilotInvalidAreas),
            ("areas", ["  "], SEPilotInvalidAreas),
            ("areas", [5], SEPilotInvalidAreas),
            ("areas", None, SEPilotInvalidAreas),
            ("others", "T2.02", SEPilotInvalidOthers),
            ("others", ["T2.2"], SEPilotInvalidOthers),
            ("others", [5], SEPilotInvalidOthers),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: Type[Exception]) -> None:
        data = valid_data()
        data[field] = value

        with pytest.raises(exception):
            Pilot.model_validate(data)

    def test_the_pilot_listed_among_the_others_is_refused(self) -> None:
        with pytest.raises(SEPilotInvalidOthers):
            Pilot.model_validate({**valid_data(), "others": ["T2.02", "T2.01"]})

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises(ValidationError):
            Pilot.model_validate({**valid_data(), "colour": "red"})

    def test_round_trip(self) -> None:
        pilot = Pilot.model_validate(valid_data())

        assert Pilot.model_validate(pilot.model_dump()) == pilot
        assert Pilot.model_validate_json(pilot.model_dump_json()) == pilot

    def test_the_model_is_frozen(self) -> None:
        pilot = Pilot.model_validate(valid_data())

        with pytest.raises(ValidationError):
            pilot.label = "Other"

    @pytest.mark.parametrize(
        "exception",
        [
            SEPilotInvalidAreas,
            SEPilotInvalidKind,
            SEPilotInvalidLabel,
            SEPilotInvalidOthers,
            SEPilotInvalidPilot,
        ],
    )
    def test_every_field_exception_is_an_invalid_model_exception(self, exception: Type[Exception]) -> None:
        assert issubclass(exception, SEInvalidPilotException)
        assert issubclass(SEInvalidPilotException, SEInvalidModelException)
