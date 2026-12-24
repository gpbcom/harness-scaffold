from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.payload.project.exception import (
    SEInvalidLinearProjectPayloadException,
    SELinearProjectPayloadInvalidProject,
)
from hscaffold.model.extension.adapter.pm.linear.payload.project.project import LinearProjectPayload

VALID = {"success": True, "project": {"id": "p1", "name": "P4", "state": "planned"}}


class TestLinearProjectPayload:
    def test_defaults(self) -> None:
        payload = LinearProjectPayload.model_validate({"success": True})
        assert payload.project is None
        with pytest.raises((SEInvalidLinearProjectPayloadException, ValidationError)):
            LinearProjectPayload.model_validate({"project": VALID["project"]})

    def test_full_valid_construction(self) -> None:
        payload = LinearProjectPayload.model_validate(VALID)
        assert payload.success is True
        assert payload.project is not None
        assert (payload.project.id, payload.project.name, payload.project.state) == ("p1", "P4", "planned")
        assert LinearProjectPayload.model_validate({"success": True, "project": VALID["project"]}) == payload
        assert LinearProjectPayload(success=True, project=payload.project) == payload

    def test_none_becomes_the_default(self) -> None:
        payload = LinearProjectPayload.model_validate({"success": True, "project": None})
        assert payload.project is None
        assert payload == LinearProjectPayload.model_validate({"success": True})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("project", 3, SELinearProjectPayloadInvalidProject),
            ("project", True, SELinearProjectPayloadInvalidProject),
            ("project", "p1", SELinearProjectPayloadInvalidProject),
            ("project", ["p1"], SELinearProjectPayloadInvalidProject),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearProjectPayload.model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearProjectPayloadException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearProjectPayloadException, ValidationError)):
            LinearProjectPayload.model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        answer = LinearProjectPayload.model_validate(VALID)
        dumped = answer.model_dump()
        assert set(dumped) == {"success", "project"}
        assert LinearProjectPayload.model_validate(dumped) == answer
        assert LinearProjectPayload.model_validate_json(answer.model_dump_json()) == answer

    def test_the_model_is_frozen(self) -> None:
        answer = LinearProjectPayload.model_validate(VALID)
        with pytest.raises(ValidationError):
            answer.project = None
