from __future__ import annotations

# Third-party imports
import pytest
from pydantic import JsonValue, ValidationError

# First-party imports
from hscaffold.core.exception import SEInvalidModelException
from hscaffold.model.extension.adapter.pm.linear.connection.connection import LinearConnection
from hscaffold.model.extension.adapter.pm.linear.connection.exception import (
    SEInvalidLinearConnectionException,
    SELinearConnectionInvalidNodes,
)
from hscaffold.model.extension.adapter.pm.linear.label.label import LinearLabel

VALID = {"nodes": [{"id": "label-1", "name": "bug"}]}


class TestLinearConnection:
    def test_defaults(self) -> None:
        with pytest.raises(ValidationError):
            LinearConnection[LinearLabel].model_validate({})

    def test_full_valid_construction(self) -> None:
        connection = LinearConnection[LinearLabel].model_validate(VALID)
        assert connection.nodes == [LinearLabel(id="label-1", name="bug")]
        assert LinearConnection[LinearLabel](nodes=[LinearLabel(id="label-1", name="bug")]) == connection

    def test_none_becomes_the_default(self) -> None:
        with pytest.raises(SELinearConnectionInvalidNodes):
            LinearConnection[LinearLabel].model_validate({"nodes": None})

    @pytest.mark.parametrize(
        ("field", "value", "exception"),
        [
            ("nodes", None, SELinearConnectionInvalidNodes),
            ("nodes", (), SELinearConnectionInvalidNodes),
            ("nodes", {}, SELinearConnectionInvalidNodes),
            ("nodes", {"id": "label-1", "name": "bug"}, SELinearConnectionInvalidNodes),
            ("nodes", "bug", SELinearConnectionInvalidNodes),
            ("nodes", 3, SELinearConnectionInvalidNodes),
            ("nodes", True, SELinearConnectionInvalidNodes),
        ],
    )
    def test_rejects_bad_values(self, field: str, value: JsonValue, exception: type) -> None:
        with pytest.raises(exception) as raised:
            LinearConnection[LinearLabel].model_validate({**VALID, field: value})
        assert isinstance(raised.value, SEInvalidLinearConnectionException)
        assert isinstance(raised.value, SEInvalidModelException)

    def test_rejects_unknown_keys(self) -> None:
        with pytest.raises((SEInvalidLinearConnectionException, ValidationError)):
            LinearConnection[LinearLabel].model_validate({**VALID, "colour": "red"})

    def test_round_trip(self) -> None:
        connection = LinearConnection[LinearLabel].model_validate(VALID)
        assert set(connection.model_dump()) == {"nodes"}
        assert connection.model_dump() == VALID
        assert LinearConnection[LinearLabel].model_validate(connection.model_dump()) == connection
        assert LinearConnection[LinearLabel].model_validate_json(connection.model_dump_json()) == connection

    def test_the_model_is_frozen(self) -> None:
        connection = LinearConnection[LinearLabel].model_validate(VALID)
        with pytest.raises(ValidationError):
            connection.nodes = []
